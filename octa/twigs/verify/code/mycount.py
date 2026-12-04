"""My own counter of the vessels that stand out on circles about the avascular zone of an en face OCTA
picture (verification; nothing of the colleague's spokes.py or of the judge's measures.py is used).

    measure(img, um, valid=None, centre=None) -> {"picture": {...}, "crossings": [...]}
    counts(result, thresholds) -> per circle and threshold, per whole circle

Definitions (all mine, all different from spokes.py on purpose)

V            the 99th percentile of the picture smoothed with a Gaussian of 1 pixel (no wide-vessel finder).
centre       the centroid of the largest dark region near the middle: picture smoothed with 2 pixels, below
             0.55 of its median, opened by 2 pixels, the component with the largest inscribed circle whose
             centroid lies within 0.75 mm of the middle of the picture.
crossing     a local maximum of the picture (smoothed 1 pixel) along the circle, sampled every quarter pixel,
             with a prominence of at least 0.04 V. Two maxima of one circle less than 20 um apart are one, and
             so are two whose courses run together (within a pixel over half their length).
course       from the crossing the ridge is followed 75 um each way in steps of one pixel: of seven headings
             within 36 degrees of the present one the brightest 1.5 pixels ahead is taken, then the point is
             put on the brightest of seven places across the heading (within 1.5 pixels). The first heading is
             the direction of least change of the structure tensor (2 pixels).
persistence  brightness of a crossing: the 20th percentile of the smoothed picture along the 150 um of its
             course, over V. A capillary knot or a speckle is bright at a point; a vessel is bright all along.
             Where the course is lost (below 0.4 of the start) the values beyond count as 0.
stands out   persistence at least T. T is ABSOLUTE (a share of V), not a number of SDs of the bed: the count
             does not depend on how even the bed is. Counts are given for a list of T.
bed level    the median persistence of all crossings of the picture (most are capillaries): reported, and
             used for the second form of the threshold, contrast = (persistence - bed) / (1 - bed).
width        full width of the mean profile across the middle 60 um of the course at half height between its
             top and the 10th percentile of the profile within 70 um (not "the gap beside it").
straightness length of the 150 um of course (running mean of three points) over its chord, and the root mean
             square distance from the line fitted to it; only for a course followed to both ends inside the
             picture. "Straight" is a root mean square distance of at most STRAIGHT_RMS_UM.
angles       between the fitted line and the radius; and the direction of the fitted line in the picture
             (0 = along the rows, 90 = across the rows), to tell a scan direction from anatomy.
"""
from __future__ import annotations

import numpy as np
from scipy import ndimage as ndi
from scipy.signal import find_peaks

RADII_MM = (0.45, 0.60, 0.80, 1.00, 1.20)
THRESHOLDS = (0.45, 0.50, 0.55, 0.60, 0.65, 0.70, 0.75, 0.80)
REACH_UM = 75.0
HEADINGS = np.deg2rad(np.arange(-36.0, 36.1, 12.0))
ACROSS = np.arange(-1.5, 1.51, 0.5)


def _at(img: np.ndarray, r: np.ndarray, c: np.ndarray) -> np.ndarray:
    return ndi.map_coordinates(img, [r, c], order=1, mode="nearest")


def zone_centre(img: np.ndarray, um: float, valid: np.ndarray) -> tuple[float, float, float]:
    """(row, column, radius of the largest inscribed circle in um) of the avascular zone."""
    g = ndi.gaussian_filter(img, 2.0)
    dark = (g < 0.55 * np.median(g[valid])) & valid
    dark = ndi.binary_opening(dark, structure=ndi.generate_binary_structure(2, 1), iterations=2)
    label, n = ndi.label(dark)
    h, w = img.shape
    best, out = -1.0, (h / 2.0, w / 2.0, 0.0)
    if n == 0:
        return out
    dist = ndi.distance_transform_edt(dark)
    for k in range(1, n + 1):
        rows, cols = np.nonzero(label == k)
        if len(rows) < 20:
            continue
        cr, cc = rows.mean(), cols.mean()
        if np.hypot(cr - h / 2.0, cc - w / 2.0) * um > 750.0:
            continue
        inscribed = float(dist[rows, cols].max())
        if inscribed > best:
            best, out = inscribed, (float(cr), float(cc), inscribed * um)
    return out


def _follow(g: np.ndarray, r0: np.ndarray, c0: np.ndarray, ur: np.ndarray, uc: np.ndarray, steps: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Rows, columns and values (points, steps + 1) of the ridges followed from (r0, c0) along (ur, uc)."""
    n = len(r0)
    rows, cols, vals = np.zeros((n, steps + 1)), np.zeros((n, steps + 1)), np.zeros((n, steps + 1))
    r, c, ur, uc = r0.astype(float).copy(), c0.astype(float).copy(), ur.astype(float).copy(), uc.astype(float).copy()
    start = _at(g, r, c)
    rows[:, 0], cols[:, 0], vals[:, 0] = r, c, start
    alive = np.ones(n, dtype=bool)
    cos, sin = np.cos(HEADINGS)[None, :], np.sin(HEADINGS)[None, :]
    for k in range(1, steps + 1):
        hr = ur[:, None] * cos + uc[:, None] * sin
        hc = uc[:, None] * cos - ur[:, None] * sin
        ahead = _at(g, r[:, None] + 1.5 * hr, c[:, None] + 1.5 * hc) - 0.004 * np.abs(np.rad2deg(HEADINGS))[None, :] * start[:, None] / 12.0
        pick = np.argmax(ahead, axis=1)
        idx = np.arange(n)
        ur, uc = hr[idx, pick], hc[idx, pick]
        r, c = r + ur, c + uc
        pr, pc = -uc, ur
        across = _at(g, r[:, None] + ACROSS[None, :] * pr[:, None], c[:, None] + ACROSS[None, :] * pc[:, None])
        shift = ACROSS[np.argmax(across, axis=1)]
        r, c = r + shift * pr, c + shift * pc
        value = _at(g, r, c)
        alive &= value >= 0.4 * start
        rows[:, k], cols[:, k], vals[:, k] = r, c, np.where(alive, value, 0.0)
    return rows, cols, vals


def measure(img: np.ndarray, um: float, valid: np.ndarray | None = None, centre: tuple[float, float] | None = None, radii_mm: tuple = RADII_MM, v: float | None = None) -> dict:
    """`v`: the plateau, if it is known (synthetic pictures without a wide vessel have none to find)."""
    img = np.asarray(img, dtype=float)
    h, w = img.shape
    valid = np.ones(img.shape, dtype=bool) if valid is None else valid
    g = ndi.gaussian_filter(img, 1.0)
    v = float(np.percentile(g[valid], 99.0)) if v is None else float(v)
    zr, zc, zrad = zone_centre(img, um, valid)
    if centre is None:
        centre = (zr, zc)
    # direction of the ridge at every pixel: the eigenvector of the structure tensor with the smaller eigenvalue
    gy, gx = np.gradient(ndi.gaussian_filter(img, 1.5))
    jxx, jyy, jxy = (ndi.gaussian_filter(q, 2.0) for q in (gx * gx, gy * gy, gx * gy))
    along = 0.5 * np.arctan2(2.0 * jxy, jxx - jyy) + np.pi / 2.0  # angle of the ridge from the column axis
    steps = int(round(REACH_UM / um))
    edge = 3.0
    found = []
    shares = {}
    for radius in radii_mm:
        rp = 1000.0 * radius / um
        n = max(64, int(np.ceil(2.0 * np.pi * rp / 0.25)))
        theta = 2.0 * np.pi * np.arange(n) / n
        rows, cols = centre[0] + rp * np.sin(theta), centre[1] + rp * np.cos(theta)
        inside = (rows >= edge) & (rows <= h - 1 - edge) & (cols >= edge) & (cols <= w - 1 - edge)
        inside &= valid[np.clip(np.round(rows).astype(int), 0, h - 1), np.clip(np.round(cols).astype(int), 0, w - 1)]
        shares[radius] = float(inside.mean())
        if inside.mean() < 0.05:
            continue
        profile = np.where(inside, _at(g, rows, cols), 0.0)
        peaks, _ = find_peaks(np.r_[profile, profile, profile], prominence=0.04 * v)
        peaks = sorted({int(p - n) for p in peaks if n <= p < 2 * n and inside[p - n]})
        # two maxima of one circle less than 20 um apart are one: the brighter stays
        keep = []
        for p in sorted(peaks, key=lambda q: -profile[q]):
            if all(min(abs(p - q), n - abs(p - q)) * 0.25 * um >= 20.0 for q in keep):
                keep.append(p)
        for p in sorted(keep):
            found.append((radius, float(theta[p]), float(rows[p]), float(cols[p])))
    crossings = []
    if found:
        r0 = np.array([f[2] for f in found])
        c0 = np.array([f[3] for f in found])
        ang = along[np.clip(np.round(r0).astype(int), 0, h - 1), np.clip(np.round(c0).astype(int), 0, w - 1)]
        ur, uc = np.sin(ang), np.cos(ang)
        fr, fc, fv = _follow(g, r0, c0, ur, uc, steps)
        br, bc, bv = _follow(g, r0, c0, -ur, -uc, steps)
        pr = np.concatenate([br[:, :0:-1], fr], axis=1)
        pc = np.concatenate([bc[:, :0:-1], fc], axis=1)
        pv = np.concatenate([bv[:, :0:-1], fv], axis=1)
        offsets = np.arange(-70.0 / um, 70.0 / um + 1e-9, 0.25)
        mid = pr.shape[1] // 2
        half = max(2, int(round(30.0 / um)))
        for i, (radius, theta, row, col) in enumerate(found):
            rr, cc, vv = pr[i], pc[i], pv[i]
            entry = {"radius_mm": radius, "theta_deg": float(np.degrees(theta)), "row": row, "col": col, "peak": float(vv[mid] / v), "persistence": float(np.percentile(vv, 20.0) / v), "followed": bool((vv > 0).all())}
            whole = entry["followed"] and rr.min() >= 1 and rr.max() <= h - 2 and cc.min() >= 1 and cc.max() <= w - 2
            # the fitted line of the course
            pts = np.c_[rr - rr.mean(), cc - cc.mean()]
            _, _, vt = np.linalg.svd(pts, full_matrices=False)
            axis = vt[0]
            radial = np.array([row - centre[0], col - centre[1]])
            radial /= max(float(np.hypot(*radial)), 1e-9)
            entry["angle_to_radius_deg"] = float(np.degrees(np.arccos(min(abs(float(axis @ radial)), 1.0))))
            entry["direction_deg"] = float(np.degrees(np.arctan2(abs(axis[0]), abs(axis[1]))))  # 0 along the rows, 90 across them
            if whole:
                sr, sc = np.convolve(rr, np.ones(3) / 3.0, mode="valid"), np.convolve(cc, np.ones(3) / 3.0, mode="valid")  # running mean of three
                length = float(np.hypot(np.diff(sr), np.diff(sc)).sum())
                entry["length_over_chord"] = length / max(float(np.hypot(sr[-1] - sr[0], sc[-1] - sc[0])), 1e-9)
                entry["rms_um"] = float(np.sqrt(np.mean((pts @ vt[1]) ** 2)) * um)
            else:
                entry["length_over_chord"] = entry["rms_um"] = float("nan")
            # width: mean profile across the fitted line over the middle 60 um
            use = np.arange(mid - half, mid + half + 1)
            nr, nc = -axis[1], axis[0]
            prof = _at(img, rr[use][:, None] + offsets[None, :] * nr, cc[use][:, None] + offsets[None, :] * nc).mean(axis=0)
            prof = ndi.gaussian_filter1d(prof, 1.0)
            near = np.abs(offsets * um) <= 10.0
            top = int(np.nonzero(near)[0][np.argmax(prof[near])])
            base = float(np.percentile(prof, 10.0))
            level = 0.5 * (prof[top] + base)
            left = top
            while left > 0 and prof[left] > level:
                left -= 1
            right = top
            while right < len(prof) - 1 and prof[right] > level:
                right += 1
            if prof[left] <= level and prof[right] <= level and right > left + 1:
                xl = left + (level - prof[left]) / max(prof[left + 1] - prof[left], 1e-9)
                xr = right - (level - prof[right]) / max(prof[right - 1] - prof[right], 1e-9)
                entry["width_um"] = float((xr - xl) * 0.25 * um)
            else:
                entry["width_um"] = float("nan")
            entry["top"] = float(prof[top] / v)
            entry["base"] = base / v
            crossings.append(entry)
        # two crossings of one circle whose courses run together are one vessel (a capillary that meets a
        # vessel is followed onto it): of two courses of which one lies within a pixel of the other over half
        # its length, the one with the brighter maximum on the circle stays
        order = sorted(range(len(crossings)), key=lambda i: -crossings[i]["peak"])
        kept: list[int] = []
        for i in order:
            twin = False
            for j in kept:
                if crossings[i]["radius_mm"] != crossings[j]["radius_mm"] or np.hypot(crossings[i]["row"] - crossings[j]["row"], crossings[i]["col"] - crossings[j]["col"]) * um > 80.0:
                    continue
                d = np.hypot(pr[i][:, None] - pr[j][None, :], pc[i][:, None] - pc[j][None, :]).min(axis=1)
                if np.mean(d < 1.0) >= 0.5:
                    twin = True
                    break
            if not twin:
                kept.append(i)
        crossings = [crossings[i] for i in sorted(kept)]
    bed = float(np.median([c["persistence"] for c in crossings])) if crossings else float("nan")
    for c in crossings:
        c["contrast"] = (c["persistence"] - bed) / max(1.0 - bed, 1e-9)
    return {"picture": {"V": v, "um": um, "centre_row": float(centre[0]), "centre_col": float(centre[1]), "zone_row": zr, "zone_col": zc, "zone_inscribed_um": zrad, "bed_persistence": bed, "share_of_circle": {f"{r:.2f}": s for r, s in shares.items()}}, "crossings": crossings}


def counts(result: dict, thresholds: tuple = THRESHOLDS, key: str = "persistence", radii_mm: tuple = RADII_MM) -> dict:
    """Per circle: all crossings and the number at or above each threshold, per whole circle (count over the
    share of the circle that lies in the picture; nothing when less than half of it does)."""
    out = {}
    for radius in radii_mm:
        share = result["picture"]["share_of_circle"].get(f"{radius:.2f}", 0.0)
        mine = [c for c in result["crossings"] if c["radius_mm"] == radius]
        scale = 1.0 / share if share >= 0.5 else float("nan")
        out[f"{radius:.2f}"] = {"crossings": len(mine) * scale, **{f"{t:.2f}": sum(c[key] >= t for c in mine) * scale for t in thresholds}}
    return out


STRAIGHT_RMS_UM = 3.0


def is_straight(c: dict) -> bool:
    return bool(np.isfinite(c["rms_um"]) and c["rms_um"] <= STRAIGHT_RMS_UM)


def is_spoke(c: dict) -> bool:
    """Straight over the 150 um followed and within 20 degrees of the radius (among all crossings)."""
    return bool(is_straight(c) and c["angle_to_radius_deg"] <= 20.0)
