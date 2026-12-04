"""Vessels that stand out from the capillary bed on circles about the avascular zone of an en face
OCTA picture. One code for real exports and for renderings; nothing here knows which a picture is.

    measure(img, um, valid=None) -> {"picture": {...}, "circles": {radius: {...}}, "crossings": [...]}

A picture is a 2-D array of grey levels (0 to 255), `um` its pixel size in micrometres, `valid` the mask
of the pixels that belong to it. Plateau, vessel mask and avascular zone are those of the judge's
`measures.py` (design/judging_instrument/measure_code), unchanged.

Definitions (lengths in um; every number below is a constant of this file)

centre        the centroid of the avascular zone of `measures.avascular_zone` (the vessel-free region
              about the point of the central part of the picture that is farthest from the vessel mask);
              if no zone is found, that point itself.
circle        radius 0.30, 0.45, 0.60, 0.80, 1.00 mm about the centre (1.20 mm is added for the
              comparison with counts on node tables). The part of a circle that lies in the picture and
              more than EDGE_UM from its border is used; a count is given per whole circle (count /
              share of the circle used) when at least half of the circle is used, otherwise not at all.
crossing      a local maximum of the grey along the circle (picture smoothed with a Gaussian of 1 pixel,
              sampled every quarter pixel) that rises at least PROMINENCE x V above the higher of the
              two minima that separate it from higher ground, and reaches at least LEAST_PEAK x V.
              Every bright line that the circle cuts gives one: capillaries too.
course        from a crossing the bright line is followed 100 um each way in steps of one pixel: of 13
              headings within 45 degrees of the present one the one with the brightest two pixels ahead
              is taken (a turn costs TURN_COST x V per 45 degrees), the heading moves half way to it,
              and the point is put on the crest across the heading (within one pixel). The course
              ends where three points in a row lie, on average, below half the grey of the crossing.
              A line whose apparent width is over 30 um is followed again on the picture smoothed by
              its own width.
cross-section the mean of the grey profiles across the course (picture not smoothed, bilinear), taken
              separately over each third of the 100 um of course about the crossing (100 um as the
              judge's wide-vessel profile).
gap           on each side the first local minimum outward from the top that lies at least a quarter of
              the way down from the top to the lowest value within 90 um on that side.
brightness    the top of a cross-section within 10 um of the course, over the plateau V; the least of
              the three thirds: a vessel is as bright as it is everywhere along 100 um.
width         apparent width: full width of a cross-section at half height between top and gap, each
              side with its own gap; the least of the three thirds: a knot of capillaries, or a
              capillary that joins the side of a vessel, is wide in one third only and does not
              widen it. At least two thirds must be measurable, otherwise the crossing is left out
              and counted as "unmeasured". (Tried and worse on synthetic vessels in a bed,
              work/try2.py: the median of the thirds, +2 to +8 um; the pointwise median of all
              profiles, +5 to +10 um.)
local bed     all other crossings of all circles whose crossing point lies within BED_REACH_UM of the
              crossing (at least BED_LEAST of them, otherwise all crossings of the picture): the median
              and the robust SD (1.4826 x median absolute deviation, at least SD_FLOOR) of their
              brightness and of their width, computed again without the values more than CLIP SDs
              above the median until nothing changes. Most crossings are capillaries, so these are
              the bed's; the clipping keeps it so where wide vessels converge (work/try7.py). The
              crossings that stand out (next entry) are then taken out of every local bed and the
              beds are computed again, up to ROUNDS times or until nothing changes.
stands out    excess of brightness = (brightness - bed median) / bed SD, excess of width likewise; a
              crossing stands out when its two excesses, a negative one counted as nothing, add up
              to at least EXCESS (4). So a vessel four bed SDs brighter than the capillaries about it
              stands out, and so does one two SDs brighter and two SDs wider. (Tried, work/try5.py,
              try7.py, try9.py: either excess at least 3 gives 2.5 alarms per circle on a bed alone
              where this rule gives 1.2; a sum of 5 gives 0.4 and loses a third of the vessels of
              20 to 26 um.) A vessel that stands out is "wide" if its width is at least WIDE_UM
              (35 um, the judge's wide vessel) and "thin" otherwise.
duplicates    two crossings of one circle whose points lie closer than 0.6 x the larger width are one
              vessel; the wider one is kept (a wide vessel can give two maxima).
straightness  length of the course over its chord, over the 200 um followed (1.00 is straight); given
              only when the whole 200 um lie in the picture. Also the root mean square distance of the
              course from the straight line fitted to it.
angle         between the course within 50 um of the crossing (principal axis of its points) and the
              radius through the crossing: 0 degrees is a spoke, 90 degrees runs round the zone.
spoke         a crossing that is straight (length over chord at most STRAIGHT) and within SPOKE_DEG of
              the radius. Counted among the vessels that stand out, and among all crossings: a thin
              straight line need not stand out to be seen as a line.
direction     of all crossings of a circle: the share within SPOKE_DEG of the radius and the mean of
              cos(2 angle). A line is the more likely to cross a circle the nearer it runs to the
              radius (as the cosine of its angle), so a bed without any direction gives sin(20
              degrees) = 0.34 and +0.33, not 0.22 and 0.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi
from scipy.signal import find_peaks

JUDGE = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/judging_instrument/measure_code")
if str(JUDGE) not in sys.path:
    sys.path.insert(0, str(JUDGE))
import measures as ms  # noqa: E402

RADII_MM = (0.30, 0.45, 0.60, 0.80, 1.00, 1.20)
EDGE_UM = 30.0
PROMINENCE = 0.06
LEAST_PEAK = 0.25
TURN_COST = 0.02
LOST = 0.5  # a course ends where it falls below this share of the grey at the crossing
FOLLOW_UM = 100.0
SECTION_UM = 50.0
REACH_UM = 90.0
BED_REACH_UM = 400.0
BED_LEAST = 15
SD_FLOOR_BRIGHT = 0.02  # of V
SD_FLOOR_WIDTH = 1.5  # um
EXCESS = 4.0
CLIP = 2.5
ROUNDS = 4
WIDE_UM = 35.0
STRAIGHT = 1.03
SPOKE_DEG = 20.0
FAN = np.deg2rad(np.arange(-45.0, 45.1, 7.5))


def _sample(img: np.ndarray, rows: np.ndarray, cols: np.ndarray) -> np.ndarray:
    return ndi.map_coordinates(img, [rows, cols], order=1, mode="nearest")


def plateau_and_centre(img: np.ndarray, um: float, valid: np.ndarray) -> dict:
    """Plateau V, the avascular zone and its centre, with the judge's functions."""
    wide = ms.wide_vessels(img, um, valid)
    v = float(wide["V"]) if wide is not None else float(np.percentile(ndi.gaussian_filter(img, 0.7)[valid], 99.5))
    mask = ms.vessel_mask(img, valid, v)
    zone = ms.avascular_zone(mask, um, valid)
    out = {"V": v, "V_from_wide_vessels": wide is not None, "zone_ok": bool(zone["ok"]), "zone_area_mm2": float(zone["area_mm2"]), "zone_inscribed_radius_um": float(zone["inscribed_radius_um"])}
    if zone["ok"] and zone["region"].any():
        rows, cols = np.nonzero(zone["region"])
        out.update({"centre_row": float(rows.mean()), "centre_col": float(cols.mean()), "centre_from": "centroid of the zone"})
    else:
        out.update({"centre_row": float(zone["row"]), "centre_col": float(zone["col"]), "centre_from": "farthest point from the vessel mask"})
    return out


def ring_crossings(smooth: np.ndarray, valid: np.ndarray, v: float, centre: tuple[float, float], radius_px: float, edge_px: float) -> dict:
    """Local maxima of the smoothed picture along a circle. Returns their angles (radians, from the
    +column axis towards +row), points, heights and the share of the circle that was used."""
    n = max(64, int(np.ceil(2.0 * np.pi * radius_px / 0.25)))
    theta = 2.0 * np.pi * np.arange(n) / n
    rows = centre[0] + radius_px * np.sin(theta)
    cols = centre[1] + radius_px * np.cos(theta)
    h, w = smooth.shape
    inside = (rows >= edge_px) & (rows <= h - 1 - edge_px) & (cols >= edge_px) & (cols <= w - 1 - edge_px)
    inside &= valid[np.clip(np.round(rows).astype(int), 0, h - 1), np.clip(np.round(cols).astype(int), 0, w - 1)]
    share = float(inside.mean())
    out = {"share": share, "theta": np.zeros(0), "row": np.zeros(0), "col": np.zeros(0), "peak": np.zeros(0)}
    if share < 0.05:
        return out
    profile = _sample(smooth, rows, cols)
    found = []
    if inside.all():
        tripled = np.r_[profile, profile, profile]
        peaks, _ = find_peaks(tripled, prominence=PROMINENCE * v, height=LEAST_PEAK * v)
        found = [int(p - n) for p in peaks if n <= p < 2 * n]
    else:
        start = int(np.nonzero(~inside)[0][0])
        order = (np.arange(n) + start) % n  # the rotated circle begins outside the picture
        ok = inside[order]
        edges = np.nonzero(np.diff(np.r_[False, ok, False].astype(int)))[0]
        for lo, hi in zip(edges[::2], edges[1::2]):
            if hi - lo < 8:
                continue
            arc = profile[order[lo:hi]]
            peaks, _ = find_peaks(arc, prominence=PROMINENCE * v, height=LEAST_PEAK * v)
            found.extend(int(order[lo + p]) for p in peaks)
    index = np.array(sorted(found), dtype=int)
    out.update({"theta": theta[index], "row": rows[index], "col": cols[index], "peak": profile[index]})
    return out


def follow(smooth: np.ndarray, row: np.ndarray, col: np.ndarray, ur: np.ndarray, uc: np.ndarray, steps: int, v: float, lost_below: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Follow bright lines from the points (row, col) with the headings (ur, uc), all at once:
    arrays (points, steps + 1) of rows and columns, the first column being the starting points.
    A course ends (NaN from there on) where three points in a row lie below `lost_below` on average."""
    count = len(row)
    rows = np.full((count, steps + 1), np.nan)
    cols = np.full((count, steps + 1), np.nan)
    rows[:, 0], cols[:, 0] = row, col
    alive = np.ones(count, dtype=bool)
    recent = np.tile(_sample(smooth, row.astype(float), col.astype(float))[:, None], (1, 3))
    r, c, ur, uc = row.astype(float).copy(), col.astype(float).copy(), ur.astype(float).copy(), uc.astype(float).copy()
    cos, sin = np.cos(FAN)[None, :], np.sin(FAN)[None, :]
    cost = TURN_COST * v * np.abs(FAN)[None, :] / (np.pi / 4.0)
    across = np.array([-1.0, -0.5, 0.0, 0.5, 1.0])
    for step in range(1, steps + 1):
        hr = ur[:, None] * cos + uc[:, None] * sin
        hc = uc[:, None] * cos - ur[:, None] * sin
        ahead = 0.5 * (_sample(smooth, r[:, None] + hr, c[:, None] + hc) + _sample(smooth, r[:, None] + 2.0 * hr, c[:, None] + 2.0 * hc))
        best = np.argmax(ahead - cost, axis=1)
        pick = np.arange(count)
        nr, nc = ur + hr[pick, best], uc + hc[pick, best]
        norm = np.maximum(np.hypot(nr, nc), 1e-9)
        ur, uc = nr / norm, nc / norm
        r, c = r + ur, c + uc
        # onto the crest across the heading
        pr, pc = -uc, ur
        values = _sample(smooth, r[:, None] + across[None, :] * pr[:, None], c[:, None] + across[None, :] * pc[:, None])
        top = np.argmax(values, axis=1)
        shift = across[top]
        inner = (top > 0) & (top < len(across) - 1)
        a, b, d = values[pick, np.maximum(top - 1, 0)], values[pick, top], values[pick, np.minimum(top + 1, len(across) - 1)]
        bend = a - 2.0 * b + d
        fine = np.where(inner & (bend < 0), 0.5 * (a - d) / np.where(bend < 0, bend, -1.0), 0.0)
        shift = shift + 0.5 * np.clip(fine, -0.5, 0.5)
        r, c = r + shift * pr, c + shift * pc
        recent[:, step % 3] = _sample(smooth, r, c)
        alive &= recent.mean(axis=1) >= lost_below
        rows[:, step], cols[:, step] = np.where(alive, r, np.nan), np.where(alive, c, np.nan)
    return rows, cols


def _first_gap(profile: np.ndarray, top: int, step: int, reach: int) -> int | None:
    """Index of the gap beside the top on one side (see the definitions); None if there is none."""
    n = len(profile)
    end = top + step * reach
    end = min(max(end, 0), n - 1)
    side = profile[top : end + step : step] if step > 0 else profile[top : (end - 1 if end > 0 else None) : -1]
    if len(side) < 4:
        return None
    level = profile[top] - 0.25 * (profile[top] - float(side.min()))
    for k in range(1, len(side) - 1):
        if side[k] <= level and side[k] <= side[k - 1] and side[k] < side[k + 1]:
            return top + step * k
    last = len(side) - 1
    return top + step * last if side[last] <= level else None


def cross_section(profile: np.ndarray, t_um: np.ndarray) -> dict:
    """Top, gaps and width at half height of a mean profile across a line centred near t = 0."""
    smooth = ndi.gaussian_filter1d(profile, 1.0)  # samples are a quarter pixel apart
    near = np.nonzero(np.abs(t_um) <= 10.0)[0]
    top = int(near[np.argmax(smooth[near])])
    step_um = float(t_um[1] - t_um[0])
    reach = int(round(REACH_UM / step_um))
    left, right = _first_gap(smooth, top, -1, reach), _first_gap(smooth, top, 1, reach)
    if left is None or right is None:
        return {}
    peak = float(smooth[top])
    gap_left, gap_right = float(smooth[left]), float(smooth[right])
    half_left = ms.crossing(smooth, t_um, top, -1, 0.5 * (peak + gap_left))
    half_right = ms.crossing(smooth, t_um, top, 1, 0.5 * (peak + gap_right))
    if not (np.isfinite(half_left) and np.isfinite(half_right)):
        return {}
    return {"top": peak, "gap": 0.5 * (gap_left + gap_right), "width_um": float(half_right - half_left), "offset_um": float(t_um[top])}


def _course(smooth: np.ndarray, row: np.ndarray, col: np.ndarray, across_r: np.ndarray, across_c: np.ndarray, steps: int, v: float) -> tuple[np.ndarray, np.ndarray]:
    """The course through each crossing: (points, 2 steps + 1) rows and columns, crossing in the middle."""
    along_r, along_c = -across_c, across_r
    lost_below = LOST * _sample(smooth, row.astype(float), col.astype(float))
    fr, fc = follow(smooth, row, col, along_r, along_c, steps, v, lost_below)
    br, bc = follow(smooth, row, col, -along_r, -along_c, steps, v, lost_below)
    return np.concatenate([br[:, :0:-1], fr], axis=1), np.concatenate([bc[:, :0:-1], fc], axis=1)


def _sections(img: np.ndarray, rows: np.ndarray, cols: np.ndarray, um: float) -> list[dict]:
    """Cross-section measures of every course from its middle part (100 um), in three thirds: the
    width and the top are the least of the thirds, the gap their mean. A course of which fewer than
    two thirds can be measured gives nothing."""
    mid = rows.shape[1] // 2
    half = max(3, int(round(SECTION_UM / um)))
    index = np.arange(mid - half, mid + half + 1)
    thirds = np.array_split(index, 3)
    offsets = np.arange(-REACH_UM / um - 2.0, REACH_UM / um + 2.0 + 1e-6, 0.25)
    t_um = offsets * um
    out = []
    for i in range(len(rows)):
        r, c = rows[i], cols[i]
        ok = np.isfinite(r) & np.isfinite(c)
        rs, cs = _smoothed(r), _smoothed(c)
        tr, tc = np.gradient(rs), np.gradient(cs)
        norm = np.hypot(tr, tc)
        found = []
        for third in thirds:
            use = third[ok[third] & np.isfinite(norm[third]) & (norm[third] > 1e-9)]
            if len(use) < max(2, len(third) - 1):
                continue
            nr, nc = -tc[use] / norm[use], tr[use] / norm[use]
            profiles = _sample(img, r[use][:, None] + offsets[None, :] * nr[:, None], c[use][:, None] + offsets[None, :] * nc[:, None])
            m = cross_section(profiles.mean(axis=0), t_um)
            if m:
                found.append(m)
        if len(found) < 2:
            out.append({})
            continue
        out.append({"top": float(np.min([m["top"] for m in found])), "gap": float(np.mean([m["gap"] for m in found])), "width_um": float(np.min([m["width_um"] for m in found])), "thirds": len(found)})
    return out


def _smoothed(values: np.ndarray) -> np.ndarray:
    """Running mean of three along a course that may end in NaN (the ends keep their values)."""
    out = values.copy()
    inner = np.isfinite(values[:-2]) & np.isfinite(values[1:-1]) & np.isfinite(values[2:])
    out[1:-1] = np.where(inner, (values[:-2] + values[1:-1] + values[2:]) / 3.0, values[1:-1])
    return out


def _shape(rows: np.ndarray, cols: np.ndarray, um: float, centre: tuple[float, float], inside) -> dict:
    """Straightness over the whole course and the angle to the radius at its middle."""
    mid = len(rows) // 2
    followed = np.isfinite(rows) & np.isfinite(cols)
    out = {"length_over_chord": float("nan"), "rms_um": float("nan"), "angle_deg": float("nan"), "followed_um": float((followed.sum() - 1) * um)}
    sr, sc = _smoothed(rows), _smoothed(cols)
    if followed.all() and inside(rows, cols).all():
        length = float(np.hypot(np.diff(sr), np.diff(sc)).sum())
        chord = float(np.hypot(sr[-1] - sr[0], sc[-1] - sc[0]))
        out["length_over_chord"] = length / max(chord, 1e-9)
        pts = np.stack([sr - sr.mean(), sc - sc.mean()], axis=1)
        _, _, vt = np.linalg.svd(pts, full_matrices=False)
        out["rms_um"] = float(np.sqrt(np.mean((pts @ vt[1]) ** 2)) * um)
    half = max(2, int(round(SECTION_UM / um)))
    part = slice(mid - half, mid + half + 1)
    keep = followed[part]
    pts = np.stack([sr[part][keep] - sr[part][keep].mean(), sc[part][keep] - sc[part][keep].mean()], axis=1) if keep.sum() >= 5 else np.full((1, 2), np.nan)
    if np.isfinite(pts).all():
        _, _, vt = np.linalg.svd(pts, full_matrices=False)
        radial = np.array([rows[mid] - centre[0], cols[mid] - centre[1]])
        radial /= max(np.hypot(*radial), 1e-9)
        out["angle_deg"] = float(np.degrees(np.arccos(np.clip(abs(float(vt[0] @ radial)), 0.0, 1.0))))
    return out


def measure(img: np.ndarray, um: float, valid: np.ndarray | None = None, radii_mm: tuple = RADII_MM, centre: tuple[float, float] | None = None, excess: float = EXCESS) -> dict:
    """Everything about the vessels on the circles of one picture (see the definitions at the top).
    `centre` (row, column) replaces the centre found in the picture, for tests."""
    img = np.asarray(img, dtype=float)
    valid = np.ones(img.shape, dtype=bool) if valid is None else valid
    picture = plateau_and_centre(img, um, valid)
    v = picture["V"]
    if centre is None:
        centre = (picture["centre_row"], picture["centre_col"])
    h, w = img.shape
    edge_px = EDGE_UM / um
    smooth1 = ndi.gaussian_filter(img, 1.0)
    hess = ms.hessian(img, 1.5)
    steps = int(round(FOLLOW_UM / um))

    def inside(rows, cols):
        ok = np.isfinite(rows) & np.isfinite(cols)
        ok &= (rows >= 1) & (rows <= h - 2) & (cols >= 1) & (cols <= w - 2)
        rr, cc = np.clip(np.round(np.nan_to_num(rows)).astype(int), 0, h - 1), np.clip(np.round(np.nan_to_num(cols)).astype(int), 0, w - 1)
        return ok & valid[rr, cc]

    rings, rows0, cols0, radius_of, theta0, peak0 = {}, [], [], [], [], []
    for radius in radii_mm:
        ring = ring_crossings(smooth1, valid, v, centre, 1000.0 * radius / um, edge_px)
        rings[radius] = ring
        rows0.append(ring["row"]), cols0.append(ring["col"]), theta0.append(ring["theta"]), peak0.append(ring["peak"])
        radius_of.append(np.full(len(ring["row"]), radius))
    rows0, cols0, theta0, peak0, radius_of = (np.concatenate(x) for x in (rows0, cols0, theta0, peak0, radius_of))
    count = len(rows0)
    crossings: list[dict] = []
    unmeasured: dict = {}
    if count:
        ri, ci = np.clip(np.round(rows0).astype(int), 0, h - 1), np.clip(np.round(cols0).astype(int), 0, w - 1)
        ar, ac = hess["across_r"][ri, ci], hess["across_c"][ri, ci]
        rows, cols = _course(smooth1, rows0, cols0, ar, ac, steps, v)
        sections = _sections(img, rows, cols, um)
        # a wide line is followed again on the picture smoothed by its own width
        width = np.array([s.get("width_um", np.nan) for s in sections])
        for sigma_px, lo, hi in ((2.0, 30.0, 45.0), (3.0, 45.0, 70.0), (4.5, 70.0, 1e9)):
            again = np.nonzero((width > lo) & (width <= hi))[0]
            if len(again) == 0:
                continue
            smooth_wide = ndi.gaussian_filter(img, sigma_px)
            hess_wide = ms.hessian(img, sigma_px)
            # start on the crest of the wide line: the brightest point across it within its half width
            t = np.arange(-0.5 * hi / um if hi < 1e8 else -60.0 / um, (0.5 * hi / um if hi < 1e8 else 60.0 / um) + 0.01, 0.5)
            pr, pc = ar[again], ac[again]
            line = _sample(smooth_wide, rows0[again][:, None] + t[None, :] * pr[:, None], cols0[again][:, None] + t[None, :] * pc[:, None])
            limit = 0.5 * width[again][:, None] / um
            line = np.where(np.abs(t)[None, :] <= limit, line, -np.inf)
            best = t[np.argmax(line, axis=1)]
            r0, c0 = rows0[again] + best * pr, cols0[again] + best * pc
            ri2, ci2 = np.clip(np.round(r0).astype(int), 0, h - 1), np.clip(np.round(c0).astype(int), 0, w - 1)
            rw, cw = _course(smooth_wide, r0, c0, hess_wide["across_r"][ri2, ci2], hess_wide["across_c"][ri2, ci2], steps, v)
            sw = _sections(img, rw, cw, um)
            for k, i in enumerate(again):
                if sw[k]:
                    rows[i], cols[i], sections[i] = rw[k], cw[k], sw[k]
        for i in range(count):
            s = sections[i]
            if not s:
                unmeasured[float(radius_of[i])] = unmeasured.get(float(radius_of[i]), 0) + 1
                continue
            entry = {"radius_mm": float(radius_of[i]), "theta_deg": float(np.degrees(theta0[i])), "row": float(rows0[i]), "col": float(cols0[i]), "brightness": s["top"] / v, "gap": s["gap"] / v, "width_um": s["width_um"]}
            entry.update(_shape(rows[i], cols[i], um, centre, inside))
            entry["_course"] = (rows[i], cols[i])
            crossings.append(entry)
    crossings = _without_duplicates(crossings, um)
    _against_the_bed(crossings, um, excess)
    circles = {}
    for radius in radii_mm:
        mine = [c for c in crossings if c["radius_mm"] == radius]
        circles[radius] = _summary(mine, rings[radius]["share"], radius)
        circles[radius]["unmeasured"] = int(unmeasured.get(float(radius), 0))
    return {"picture": {**picture, "um": um, "pixels": [int(h), int(w)], "centre_used_row": float(centre[0]), "centre_used_col": float(centre[1])}, "circles": circles, "crossings": crossings}


def _without_duplicates(crossings: list[dict], um: float) -> list[dict]:
    keep = [True] * len(crossings)
    order = sorted(range(len(crossings)), key=lambda i: -crossings[i]["width_um"])
    for a_pos, i in enumerate(order):
        if not keep[i]:
            continue
        for j in order[a_pos + 1 :]:
            if keep[j] and crossings[i]["radius_mm"] == crossings[j]["radius_mm"]:
                apart = np.hypot(crossings[i]["row"] - crossings[j]["row"], crossings[i]["col"] - crossings[j]["col"]) * um
                if apart < 0.6 * crossings[i]["width_um"]:
                    keep[j] = False
    return [c for c, k in zip(crossings, keep) if k]


def _robust(values: np.ndarray, floor: float) -> tuple[float, float]:
    """Median and robust SD of the bed among `values`: values more than CLIP SDs above the median are
    taken out and both are computed again, until nothing changes (vessels that converge on the zone
    can be a third of the crossings near it; without this they would hide each other)."""
    keep = np.ones(len(values), dtype=bool)
    median, sd = float(np.median(values)), floor
    for _ in range(12):
        median = float(np.median(values[keep]))
        sd = max(float(1.4826 * np.median(np.abs(values[keep] - median))), floor)
        new = values <= median + CLIP * sd
        if (new == keep).all() or new.sum() < 5:
            break
        keep = new
    return median, sd


def _against_the_bed(crossings: list[dict], um: float, excess: float) -> None:
    if not crossings:
        return
    place = np.array([[c["row"], c["col"]] for c in crossings]) * um
    bright = np.array([c["brightness"] for c in crossings])
    width = np.array([c["width_um"] for c in crossings])
    count = len(crossings)
    apart = np.hypot(place[:, None, 0] - place[None, :, 0], place[:, None, 1] - place[None, :, 1])
    bed = np.ones(count, dtype=bool)  # crossings that count as bed: all at first, then those that do not stand out
    for _ in range(ROUNDS):
        total = np.full(count, np.nan)
        stats = np.full((count, 6), np.nan)
        for i in range(count):
            near = (apart[i] <= BED_REACH_UM) & bed
            near[i] = False
            if near.sum() < BED_LEAST:
                near = bed.copy()
                near[i] = False
            if near.sum() < 3:
                continue
            mb, sb = _robust(bright[near], SD_FLOOR_BRIGHT)
            mw, sw = _robust(width[near], SD_FLOOR_WIDTH)
            zb, zw = (bright[i] - mb) / sb, (width[i] - mw) / sw
            stats[i] = (mb, sb, mw, sw, zb, zw)
            total[i] = max(zb, 0.0) + max(zw, 0.0)
        new_bed = ~(total >= excess)
        if (new_bed == bed).all():
            break
        bed = new_bed
    for i, c in enumerate(crossings):
        mb, sb, mw, sw, zb, zw = (float(x) for x in stats[i])
        c.update({"bed_brightness": mb, "bed_brightness_sd": sb, "bed_width_um": mw, "bed_width_sd_um": sw, "z_brightness": zb, "z_width": zw, "excess": float(total[i])})
        c["stands_out"] = bool(np.isfinite(total[i]) and total[i] >= excess)
        c["wide"] = bool(c["stands_out"] and c["width_um"] >= WIDE_UM)


def is_spoke(c: dict) -> bool:
    return bool(np.isfinite(c["length_over_chord"]) and c["length_over_chord"] <= STRAIGHT and np.isfinite(c["angle_deg"]) and c["angle_deg"] <= SPOKE_DEG)


def _summary(crossings: list[dict], share: float, radius_mm: float) -> dict:
    """Counts per whole circle and the medians of the vessels that stand out."""
    out = {"share_of_circle": share, "counted": bool(share >= 0.5)}
    scale = 1.0 / share if share >= 0.5 else float("nan")
    out_s = [c for c in crossings if c.get("stands_out")]
    thin = [c for c in out_s if not c["wide"]]
    wide = [c for c in out_s if c["wide"]]
    out["crossings"] = len(crossings) * scale
    out["crossings_per_mm"] = len(crossings) * scale / (2.0 * np.pi * radius_mm) if share >= 0.5 else float("nan")
    out["stand_out"] = len(out_s) * scale
    out["stand_out_wide"] = len(wide) * scale
    out["stand_out_thin"] = len(thin) * scale
    out["spokes_standing_out"] = sum(is_spoke(c) for c in out_s) * scale
    out["spokes_all_crossings"] = sum(is_spoke(c) for c in crossings) * scale
    out["spokes_not_standing_out"] = sum(is_spoke(c) for c in crossings if not c.get("stands_out")) * scale
    for name, group in (("stand_out", out_s), ("thin", thin), ("wide", wide), ("all", crossings)):
        for key in ("width_um", "brightness", "length_over_chord", "rms_um", "angle_deg"):
            values = np.array([c[key] for c in group], dtype=float)
            values = values[np.isfinite(values)]
            out[f"{name}_{key}_median"] = float(np.median(values)) if len(values) else float("nan")
        loc = np.array([c["length_over_chord"] for c in group], dtype=float)
        ang = np.array([c["angle_deg"] for c in group], dtype=float)
        ang = ang[np.isfinite(ang)]
        out[f"{name}_followed_200um"] = float(np.isfinite(loc).mean()) if len(loc) else float("nan")
        out[f"{name}_share_straight"] = float(np.mean(loc[np.isfinite(loc)] <= STRAIGHT)) if np.isfinite(loc).any() else float("nan")
        out[f"{name}_share_within_{int(SPOKE_DEG)}deg"] = float(np.mean(ang <= SPOKE_DEG)) if len(ang) else float("nan")
        out[f"{name}_cos2_mean"] = float(np.mean(np.cos(2.0 * np.radians(ang)))) if len(ang) else float("nan")
    bed_b = np.array([c.get("bed_brightness", np.nan) for c in crossings], dtype=float)
    bed_w = np.array([c.get("bed_width_um", np.nan) for c in crossings], dtype=float)
    bed_bs = np.array([c.get("bed_brightness_sd", np.nan) for c in crossings], dtype=float)
    bed_ws = np.array([c.get("bed_width_sd_um", np.nan) for c in crossings], dtype=float)
    for key, values in (("bed_brightness", bed_b), ("bed_brightness_sd", bed_bs), ("bed_width_um", bed_w), ("bed_width_sd_um", bed_ws)):
        out[f"{key}_median"] = float(np.nanmedian(values)) if np.isfinite(values).any() else float("nan")
    return out


def plain(result: dict, with_crossings: bool = True) -> dict:
    """The result without arrays, for a JSON file."""
    out = {"picture": dict(result["picture"]), "circles": {f"{r:.2f}": dict(v) for r, v in result["circles"].items()}}
    if with_crossings:
        out["crossings"] = [{k: (float(v) if isinstance(v, (np.floating, float)) else v) for k, v in c.items() if not k.startswith("_")} for c in result["crossings"]]
    return out
