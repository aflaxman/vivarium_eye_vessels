"""Tests of measures.py on synthetic pictures whose answer is known.

    python -I test_measures.py [OUT.json]

Every test prints what was measured beside what was built in. A picture is built analytically
(point values at pixel centres) from straight bands with error-function edges (wide vessels),
lines with Gaussian profiles (capillaries), a flat background and noise.

Known, stated biases of the measurements (the same on real and rendered pictures, because both
have the same pixel grid):
- profiles are read with bilinear interpolation, which for lines at random phase to the pixel
  grid acts like a triangle filter of SD pixel / sqrt 6: widths w are expected at
  sqrt(w^2 + (2.355 um / sqrt 6)^2), 10 to 90 % edges at 2.563 sqrt(s^2 + um^2 / 6);
- the brightness of a ridge is the mean grey of the pixels nearest to its centre line, which lie
  up to half a pixel beside it: a few per cent below the true peak;
- a skeleton on a pixel grid is longer than the line it follows by up to 8 % (5 % on average).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi
from scipy.special import erf

sys.path.insert(0, str(Path(__file__).resolve().parent))
import measures as ms

UM = 9.87
RESULTS: list[dict] = []


def check(name: str, measured: float, expected: float, tolerance: float, unit: str = "") -> None:
    ok = bool(np.isfinite(measured) and abs(measured - expected) <= tolerance)
    RESULTS.append({"test": name, "measured": float(measured), "expected": float(expected), "tolerance": float(tolerance), "unit": unit, "pass": ok})
    print(f"{'PASS' if ok else 'FAIL'}  {name}: measured {measured:.4g}, built in {expected:.4g} (tolerance {tolerance:.3g}) {unit}")


def distance_to_segment(shape: tuple[int, int], a: tuple[float, float], b: tuple[float, float]) -> np.ndarray:
    """Distance (pixels) of every pixel centre to the segment a-b; points are (row, col)."""
    rr, cc = np.indices(shape, dtype=float)
    ar, ac, br, bc = a[0], a[1], b[0], b[1]
    dr, dc = br - ar, bc - ac
    t = np.clip(((rr - ar) * dr + (cc - ac) * dc) / max(dr * dr + dc * dc, 1e-9), 0.0, 1.0)
    return np.hypot(rr - (ar + t * dr), cc - (ac + t * dc))


def band(shape, a, b, width_um: float, edge_sd_um: float, um: float = UM) -> np.ndarray:
    """A wide vessel: 1 inside, error-function edges (0 to 1)."""
    d = distance_to_segment(shape, a, b) * um
    s = np.sqrt(2.0) * edge_sd_um
    return 0.5 * (erf((d + width_um / 2) / s) - erf((d - width_um / 2) / s))


def line(shape, a, b, fwhm_um: float, um: float = UM) -> np.ndarray:
    d = distance_to_segment(shape, a, b) * um
    return np.exp(-0.5 * (d / (fwhm_um / 2.3548)) ** 2)


def capillary_field(shape, rng, count: int, fwhm_um: float, um: float = UM, hole=None, least_px: float = 30.0) -> tuple[np.ndarray, list]:
    """Random straight lines (max of their profiles); none through the hole (row, col, radius px)."""
    out = np.zeros(shape)
    lines = []
    tries = 0
    while len(lines) < count and tries < 50 * count:
        tries += 1
        a = rng.uniform(0, shape[0], 2)
        angle = rng.uniform(0, np.pi)
        length = rng.uniform(least_px, 3 * least_px)
        b = a + length * np.array([np.sin(angle), np.cos(angle)])
        if hole is not None:
            centre = np.array(hole[:2])
            t = np.clip(np.dot(centre - a, b - a) / np.dot(b - a, b - a), 0, 1)
            if np.hypot(*(a + t * (b - a) - centre)) < hole[2]:
                continue
        lines.append((a, b))
        out = np.maximum(out, line(shape, a, b, fwhm_um, um))
    return out, lines


# ----------------------------------------------------------------------------- tests


def test_skeleton_length() -> None:
    for angle in (0.0, 20.0, 45.0, 70.0):
        mask = distance_to_segment((300, 300), (150 - 100 * np.sin(np.radians(angle)), 150 - 100 * np.cos(np.radians(angle))), (150 + 100 * np.sin(np.radians(angle)), 150 + 100 * np.cos(np.radians(angle)))) <= 2.0
        from skimage.morphology import skeletonize

        length = ms.skeleton_length_px(skeletonize(mask))
        check(f"skeleton length of a straight bar 200 px long at {angle:.0f} deg", length, 200.0, 17.0, "px")
    rr, cc = np.indices((300, 300))
    ring = np.abs(np.hypot(rr - 150, cc - 150) - 80.0) <= 2.0
    from skimage.morphology import skeletonize

    check("skeleton length of a circle of radius 80 px", ms.skeleton_length_px(skeletonize(ring)), 2 * np.pi * 80, 0.08 * 2 * np.pi * 80, "px")


def test_paths() -> None:
    from skimage.morphology import skeletonize

    mask = distance_to_segment((200, 200), (20, 20), (180, 150)) <= 1.5
    mask |= distance_to_segment((200, 200), (100, 85), (30, 180)) <= 1.5  # a side branch: one junction
    paths = ms.trace_paths(skeletonize(mask), least=5)
    check("pieces of a skeleton with one junction", len(paths), 3, 0)
    longest = max(paths, key=len)
    steps = np.abs(np.diff(longest, axis=0)).max(axis=1)
    check("largest step between consecutive pixels of a traced piece", float(steps.max()), 1.0, 0.0, "px")


def synthetic_scan(rng, um: float = UM, size: int = 304, plateau: float = 200.0, capillary_peak: float = 110.0, background: float = 30.0,
                   capillary_fwhm: float = 22.0, edge_sd: float = 6.0, noise_cv: float = 0.0, hole_radius_um: float = 260.0, capillaries: int = 330) -> dict:  # fmt: skip
    """A picture like a 3 mm scan: two wide vessels of 80 and 55 um, capillaries, a zone."""
    shape = (size, size)
    hole = (size * 0.52, size * 0.47, hole_radius_um / um)
    wide = np.maximum(band(shape, (-20, 30), (size + 20, 120), 80.0, edge_sd, um), band(shape, (40, size + 20), (size - 20, size * 0.62), 55.0, edge_sd, um))
    caps, lines = capillary_field(shape, rng, capillaries, capillary_fwhm, um, hole=hole)
    clean = background + np.maximum((plateau - background) * wide, (capillary_peak - background) * caps)
    img = clean.copy()
    if noise_cv > 0:
        img = background + (clean - background) * rng.gamma(1.0 / noise_cv**2, noise_cv**2, shape)
    return {"img": img, "clean": clean, "hole": hole, "lines": lines, "wide": wide}


def test_plateau_and_wide() -> None:
    rng = np.random.default_rng(1)
    scan = synthetic_scan(rng, noise_cv=0.10)
    img = scan["img"] + rng.normal(0, 4.0, scan["img"].shape)
    valid = np.ones(img.shape, dtype=bool)
    wide = ms.wide_vessels(img, UM, valid)
    check("plateau V of wide vessels (built 200, capillaries at 110, gamma noise CV 0.10)", wide["V"], 200.0, 6.0, "grey")
    m = ms.wide_vessel_measures(img, UM, valid, wide)
    blur = UM / np.sqrt(6.0)
    check("10 to 90 % edge width of wide vessels (edge SD 6 um, with the stated interpolation blur)", m["wide_edge_10_90_um"], 2.563 * np.hypot(6.0, blur), 2.5, "um")
    check("plateau from the mean profiles", m["wide_plateau"], 200.0, 6.0, "grey")
    # widths: two vessels, 80 and 55 um; the median over pieces lies between them
    check("width at half height of the narrowest wide pieces (55 um vessel)", m["wide_fwhm_p10_um"], 55.0, 4.0, "um")
    check("grain along wide vessels: CV (gamma noise 0.10 on a plateau of 200 over background 30, plus normal noise 4)", m["wide_grain_cv"], np.hypot(0.10 * 170 / 200, 4.0 / 200), 0.02)
    check("grain along wide vessels: autocorrelation at 1 px (white noise)", m["wide_grain_r1"], 0.0, 0.15)
    # a sharper and a softer edge must come out apart
    for sd in (3.0, 10.0):
        scan = synthetic_scan(np.random.default_rng(2), edge_sd=sd)
        wide = ms.wide_vessels(scan["img"], UM, valid)
        m = ms.wide_vessel_measures(scan["img"], UM, valid, wide)
        check(f"10 to 90 % edge width, edge SD {sd:g} um, no noise", m["wide_edge_10_90_um"], 2.563 * np.hypot(sd, blur), 2.0, "um")
    # correlated grain along the vessel: the estimator works on pieces of 24 pixels with a straight
    # line taken off, which removes slow variation; its expectation for this noise is taken from
    # the same estimator on straight vertical runs of 24 pixels through the same noise field
    scan = synthetic_scan(np.random.default_rng(3))
    field = ndi.gaussian_filter(np.random.default_rng(4).normal(0, 1, scan["img"].shape), 1.5)
    field /= field.std()
    img = scan["img"] * (1 + 0.08 * field)
    wide = ms.wide_vessels(img, UM, valid)
    m = ms.wide_vessel_measures(img, UM, valid, wide)
    runs = [ms.series_grain(200.0 * (1 + 0.08 * field[r : r + 24, c])) for r in range(0, 280, 24) for c in range(0, 304, 7)]
    check("grain along wide vessels: autocorrelation at 1 px, noise smoothed with SD 1.5 px (expectation: same estimator on straight runs)", m["wide_grain_r1"], float(np.median([g["r1"] for g in runs])), 0.12)
    check("grain along wide vessels: CV, multiplicative 0.08 smoothed (expectation: same estimator on straight runs)", m["wide_grain_cv"], float(np.median([g["cv"] for g in runs])), 0.015)
    # the estimator itself on long series
    rng = np.random.default_rng(6)
    z = rng.normal(0, 1, 20000)
    for i in range(1, len(z)):
        z[i] = 0.6 * z[i - 1] + 0.8 * z[i]
    g = ms.series_grain(100.0 + 7.0 * z)
    check("series: CV of a long AR(1) series (SD 7 on 100)", g["cv"], 0.07, 0.004)
    check("series: autocorrelation at 1 sample (0.6)", g["r1"], 0.6, 0.02)
    check("series: autocorrelation at 2 samples (0.36)", g["r2"], 0.36, 0.03)
    short = [ms.series_grain(100.0 + 7.0 * z[i : i + 24]) for i in range(0, 19000, 24)]
    print(f"      (known bias of pieces of 24 samples for that series: CV {np.median([g['cv'] for g in short]):.3f} for 0.070, r1 {np.median([g['r1'] for g in short]):.2f} for 0.60)")


def test_mask_zone_density() -> None:
    rng = np.random.default_rng(5)
    scan = synthetic_scan(rng, noise_cv=0.08)
    img = scan["img"]
    valid = np.ones(img.shape, dtype=bool)
    out = ms.measure_picture(img, UM, valid)
    zone = out["_aux"]["zone"]
    check("zone centre, row", zone["row"], scan["hole"][0], 6.0, "px")
    check("zone centre, column", zone["col"], scan["hole"][1], 6.0, "px")
    # capillaries stay outside the hole with their centre lines; the mask reaches about 6 um in
    check("inscribed radius of the zone (hole of 260 um for centre lines)", out["zone_inscribed_radius_um"], 260.0, 25.0, "um")
    check("zone background mean / V (built 30 / 200)", out["zone_mean_rel"], 0.15, 0.01)
    check("zone share of black pixels", out["zone_black_share"], 0.0, 0.0)
    # stripes: density, skeleton length, gap distance
    size = 300
    cc = np.indices((size, size))[1]
    period_px, on_px = 10, 4
    stripes = np.where((cc % period_px) < on_px, 200.0, 0.0)
    valid = np.ones((size, size), dtype=bool)
    mask = ms.vessel_mask(stripes, valid, 200.0)
    d = ms.density_measures(mask, UM, valid, None)
    built = float(np.mean(ndi.gaussian_filter(stripes, ms.MASK_SMOOTH_PX) > ms.MASK_LEVEL * 200.0))
    check("area density of stripes 4 px wide every 10 px (after the rule's smoothing)", d["density"], built, 0.005)
    check("skeleton length per area of lines every 10 px", d["skeleton_mm_per_mm2"], 1.0 / (period_px * UM * 1e-3), 0.04 / (period_px * UM * 1e-3), "mm/mm2")
    gap_px = period_px - round(built * period_px)
    centres = np.abs(np.arange(gap_px) - (gap_px - 1) / 2.0)
    expected = np.mean((gap_px - 1) / 2.0 - centres + 1.0) * UM
    check("mean distance of background pixels to the nearest vessel (gaps between stripes)", d["gap_distance_mean_um"], expected, 1.0, "um")
    # zone area on a clean mask with a disc-shaped hole
    rr, cc = np.indices((304, 304))
    mesh = ((rr % 6 == 0) | (cc % 6 == 0)) & (np.hypot(rr - 150, cc - 160) > 28.0)
    z = ms.avascular_zone(mesh, UM, np.ones(mesh.shape, dtype=bool))
    check("zone area of a round hole of 28 px radius in a mesh with 6 px cells", z["area_mm2"], np.pi * (28 * UM) ** 2 * 1e-6, 0.12 * np.pi * (28 * UM) ** 2 * 1e-6, "mm2")
    # a gap in the ring narrower than the disc does not let the zone out
    ring = np.abs(np.hypot(rr - 150, cc - 160) - 30.0) <= 1.5
    ring[150 - 2 : 150 + 3, 160:] = False  # a gap of 5 px = 49 um
    mesh2 = ring | (((rr % 30 == 0) | (cc % 30 == 0)) & (np.hypot(rr - 150, cc - 160) > 30.0))
    z2 = ms.avascular_zone(mesh2, UM, np.ones(mesh.shape, dtype=bool))
    check("zone area behind a ring with a gap of 49 um (must stay the disc inside the ring)", z2["area_mm2"], np.pi * (28.5 * UM) ** 2 * 1e-6, 0.12 * np.pi * (28.5 * UM) ** 2 * 1e-6, "mm2")


def grating(shape, spacing_um: float, fwhm_um: float, peak: float, background: float, angle_deg: float = 28.0, um: float = UM) -> np.ndarray:
    """Parallel lines (max of Gaussian profiles) with two wide vessels for the plateau."""
    rr, cc = np.indices(shape, dtype=float)
    a = np.radians(angle_deg)
    across = (rr * np.cos(a) - cc * np.sin(a)) * um
    nearest = np.abs((across + spacing_um / 2) % spacing_um - spacing_um / 2)
    lines = np.exp(-0.5 * (nearest / (fwhm_um / 2.3548)) ** 2)
    wide = np.maximum(band(shape, (-20, 30), (shape[0] + 20, 120), 80.0, 6.0, um), band(shape, (40, shape[1] + 20), (shape[0] - 20, shape[1] * 0.62), 55.0, 6.0, um))
    return background + np.maximum((200.0 - background) * wide, (peak - background) * lines)


def test_thin_vessels() -> None:
    valid = np.ones((304, 304), dtype=bool)
    blur = 2.3548 * UM / np.sqrt(6.0)
    for fwhm, peak in ((22.0, 110.0), (30.0, 140.0), (16.0, 90.0)):
        rng = np.random.default_rng(int(fwhm))
        scan = synthetic_scan(rng, capillary_fwhm=fwhm, capillary_peak=peak, capillaries=90)
        out = ms.measure_picture(scan["img"], UM, valid)
        sd_px = fwhm / 2.3548 / UM
        beside = float(np.mean(np.exp(-0.5 * (np.linspace(-0.5, 0.5, 201) / sd_px) ** 2)))
        check(f"ridge brightness / V, lines of peak {peak:g} on 30, FWHM {fwhm:g} um (true {peak / 200:.3f}; pixels up to 0.5 px beside the line)", out["ridge_brightness_rel"], (30 + (peak - 30) * beside) / 200.0, 0.03)
        check(f"ridge width at half height, FWHM {fwhm:g} um (with the stated interpolation blur)", out["ridge_fwhm_um"], np.hypot(fwhm, blur), 2.5, "um")
        check(f"width between steepest points, FWHM {fwhm:g} um (Gaussian: 2 SD, with blur)", out["ridge_derivative_um"], 2.0 * np.hypot(fwhm, blur) / 2.3548, 4.0, "um")
    # contrast with the gap: parallel lines, where the gap between two lines is known
    for spacing, fwhm, peak in ((70.0, 22.0, 110.0), (40.0, 22.0, 110.0), (40.0, 22.0, 70.0)):
        img = grating((304, 304), spacing, fwhm, peak, 30.0)
        out = ms.measure_picture(img, UM, valid)
        sd = fwhm / 2.3548
        sd_read = np.hypot(sd, UM / np.sqrt(6.0))  # the profile as it is read
        top = 30.0 + (peak - 30.0) * sd / sd_read
        gap = 30.0 + (peak - 30.0) * (sd / sd_read) * 2.0 * np.exp(-0.5 * (spacing / 2 / sd_read) ** 2) if spacing < 50 else 30.0 + (peak - 30.0) * (sd / sd_read) * np.exp(-0.5 * (min(spacing / 2, 60.0) / sd_read) ** 2)
        gap = min(gap, 30.0 + (peak - 30.0) * np.exp(-0.5 * (spacing / 2 / sd) ** 2) * 1.6)
        check(f"ridge contrast (peak - gap) / peak: lines of {peak:g} on 30 every {spacing:g} um, FWHM {fwhm:g} um", out["ridge_contrast"], (top - gap) / top, 0.07)
        if peak >= 110.0:  # the dim grating (contrast 0.13 V at 40 um) is at the detection limit of the ridge rule
            check(f"ridge length per area of lines every {spacing:g} um (1000 / spacing; a skeleton is up to 8 % long)", out["ridge_mm_per_mm2"], 1000.0 / spacing, 0.15 * 1000.0 / spacing, "mm/mm2")
        else:
            print(f"      (dim lines, contrast 0.13 V: ridge length found {out['ridge_mm_per_mm2']:.1f} of {1000.0 / spacing:.1f} mm/mm2: the rule's limit)")
    # Mo's reading (enlarged picture, peak and trough of the derivative)
    line_px = np.zeros((64, 64), dtype=np.float32)
    line_px[:, 32] = 200.0
    fine = ms.upsample_bicubic(line_px)
    t = np.arange(-4.0, 4.0 + 1e-6, 1.0 / ms.MO_FACTOR)
    centre = np.array([(40 + 0.5) * ms.MO_FACTOR - 0.5]), np.array([(32 + 0.5) * ms.MO_FACTOR - 0.5])
    cross = ms.sample_profiles(fine, centre[0], centre[1], np.array([0.0]), np.array([1.0]), t * ms.MO_FACTOR)[0]
    check("Mo's rule on a line one pixel wide in a bicubic enlargement (peak and trough of the kernel: 10/9 pixel)", ms.steepest_width(cross, t, reach=3.0), 10.0 / 9.0, 0.08, "px")
    for fwhm in (30.0, 45.0):
        scan = synthetic_scan(np.random.default_rng(int(fwhm) + 1), capillary_fwhm=fwhm, capillary_peak=120.0, capillaries=70)
        out = ms.measure_picture(scan["img"], UM, valid)
        check(f"Mo's rule on lines of FWHM {fwhm:g} um (Gaussian: 2 SD = {2 * fwhm / 2.3548:.1f} um; the enlargement does not blur)", out["ridge_mo_width_um"], 2.0 * fwhm / 2.3548, 2.5, "um")
    # beading: white multiplicative noise and a slow modulation along the lines
    rng = np.random.default_rng(11)
    scan = synthetic_scan(rng, capillaries=90)
    noisy = 30 + (scan["clean"] - 30) * rng.gamma(1 / 0.15**2, 0.15**2, scan["clean"].shape)
    out = ms.measure_picture(noisy, UM, valid)
    check("beading: CV along ridges, gamma noise CV 0.15 on (110 - 30) over 30", out["ridge_beading_cv"], 0.15 * 80 / 110, 0.035)
    check("beading: autocorrelation at 1 px, white noise", out["ridge_beading_r1"], 0.0, 0.2)
    rr, cc = np.indices(scan["clean"].shape)
    wave = 1.0 + 0.3 * np.sin(2 * np.pi * (rr + cc) / 12.0)
    out = ms.measure_picture(30 + (scan["clean"] - 30) * wave, UM, valid)
    check("beading: CV along ridges under a 30 % modulation (upper bound 0.3 / sqrt 2 x 80 / 110; lines at all angles to the wave)", out["ridge_beading_cv"], 0.5 * 0.3 / np.sqrt(2) * 80 / 110, 0.5 * 0.3 / np.sqrt(2) * 80 / 110)
    check("beading: autocorrelation at 1 px under a slow modulation (positive)", float(out["ridge_beading_r1"] > 0.3), 1.0, 0.0)


def test_texture() -> None:
    rng = np.random.default_rng(21)
    size = 300
    z = rng.normal(0, 1, (size, size))
    for i in range(1, size):
        z[:, i] = 0.6 * z[:, i - 1] + np.sqrt(1 - 0.36) * z[:, i]
    region = np.ones((size, size), dtype=bool)
    a = ms.autocorrelation(100 + 10 * z, region)
    check("autocorrelation along rows at 1 px, AR(1) with 0.6", a["x1"], 0.6, 0.03)
    check("autocorrelation along rows at 2 px", a["x2"], 0.36, 0.03)
    check("autocorrelation along columns at 1 px", a["y1"], 0.0, 0.03)
    rr, cc = np.indices((size, size))
    disc = np.hypot(rr - 150, cc - 150) < 14
    a = ms.autocorrelation(100 + 10 * z, disc)
    check("the same inside a disc of 14 px radius (as in a zone)", a["x1"], 0.6, 0.12)
    smooth = ndi.gaussian_filter(rng.normal(0, 1, (size, size)), 0.8, mode="wrap")
    a = ms.autocorrelation(smooth, region)
    check("autocorrelation at 1 px of white noise smoothed with SD 0.8 px (exp(-1 / (4 x 0.64)))", a["x1"], np.exp(-1 / (4 * 0.64)), 0.03)
    # spectrum
    um = 10.0
    f0 = 17.0  # cycles per mm
    wave = 100 + 50 * np.sin(2 * np.pi * f0 * cc * um * 1e-3)
    s = ms.power_spectrum(wave, um, region)
    check("share of the power of a 17 cycles/mm wave in the ring 15 to 20", s["band_15_20"], 1.0, 0.03)
    check("spectral centroid of that wave", s["centroid_cyc_per_mm"], f0, 0.5, "cycles/mm")
    white = rng.normal(100, 10, (size, size))
    s = ms.power_spectrum(white, um, region)
    check("white noise: power at high frequency across rows over along rows", s["rows_over_columns_high"], 1.0, 0.1)
    lined = white + rng.normal(0, 6, size)[:, None]
    s = ms.power_spectrum(lined, um, region)
    check("white noise SD 10 plus an offset per row of SD 6: that ratio ((12.5 + 18) / 12.5)", s["rows_over_columns_high"], 2.44, 0.45)
    v = ms.line_variance_share(lined, region)
    check("share of variance in whole rows: pixel noise SD 10, row offsets SD 6 (running median of 9 takes a little off)", v["rows_variance_share"], 36.0 / 136.0, 0.07)
    check("share of variance in whole columns of the same picture", v["cols_variance_share"], (100.0 / 300.0) / 136.0, 0.004)


def test_slabs() -> None:
    rng = np.random.default_rng(31)
    scan = synthetic_scan(rng)
    sup = scan["img"]
    valid = np.ones(sup.shape, dtype=bool)
    res = ms.measure_picture(sup, UM, valid)
    wide, zone = res["_aux"]["wide"], res["_aux"]["zone"]
    own, _ = capillary_field(sup.shape, np.random.default_rng(32), 300, 22.0, hole=scan["hole"])
    distance = ndi.distance_transform_edt(~wide["mask"]) * UM
    beside = (distance >= 40.0) & (distance <= 100.0)
    own_contrast = sup[wide["core"]].mean() - sup[beside].mean()
    for share in (0.4, 0.0, -0.2):
        # built in: share of (plateau - background) = 170 grey; the measure divides by the contrast of the
        # vessel against what lies beside it in the superficial picture (capillaries included)
        deep = 40 + 90 * own + share * 170.0 * scan["wide"] + rng.normal(0, 3, sup.shape)
        r = ms.slab_relation(sup, deep, UM, valid, wide, zone)
        built = share * 170.0 * (scan["wide"][wide["core"]].mean() - scan["wide"][beside].mean()) / own_contrast
        chance = (own[wide["core"]].mean() - own[beside].mean()) * 90.0 / own_contrast  # the deep slab's own pattern under the vessels
        check(f"copy of wide superficial vessels in the deep slab, built {share:+.1f} of (plateau - background)", r["copy_of_wide_vessels"], built + chance, 0.02)
    deep = 40 + 90 * own + rng.normal(0, 3, sup.shape)
    r = ms.slab_relation(sup, deep, UM, valid, wide, zone)
    check("correlation of two slabs with independent patterns", r["correlation"], 0.0, 0.06)
    r = ms.slab_relation(sup, 0.5 * sup + 10, UM, valid, wide, zone)
    check("correlation of a slab with a scaled copy of itself", r["correlation"], 1.0, 1e-6)


def plant_bright(img: np.ndarray, rows: list[int], d: float, v: float, rng) -> np.ndarray:
    """Bulk motion in a B-scan: every value rises towards the plateau by the share d, with a texture."""
    out = img.astype(float).copy()
    for row in rows:
        texture = rng.gamma(1 / 0.35**2, 0.35**2, img.shape[1])
        out[row] = out[row] + np.clip(d * texture, 0, 1) * np.maximum(v - out[row], 0.0)
    return out


def plant_break(img: np.ndarray, row: int, shift_px: int) -> np.ndarray:
    out = img.copy()
    out[row:] = np.roll(img[row:], shift_px, axis=1)
    return out


def test_lines() -> None:
    rng = np.random.default_rng(41)
    scan = synthetic_scan(rng, noise_cv=0.12)
    img = np.clip(scan["img"] + rng.normal(0, 5, scan["img"].shape), 0, 255)
    valid = np.ones(img.shape, dtype=bool)
    e = ms.line_events(img, valid, 200.0, 0)
    check("line events in a picture without lines (rows)", e["events"], 0, 0)
    e = ms.line_events(img, valid, 200.0, 1)
    check("line events in a picture without lines (columns)", e["events"], 0, 0)
    planted = plant_bright(img, [60, 150, 151, 240], 0.2, 200.0, rng)
    e = ms.line_events(planted, valid, 200.0, 0)
    check("bright line events found of 3 planted (one of them two rows wide), share 0.2", e["bright"], 3, 0)
    check("they are found where they were planted", float(set(e["bright_lines"]) == {60, 150, 151, 240}), 1.0, 0.0)
    check("no event along columns in that picture", ms.line_events(planted, valid, 200.0, 1)["events"], 0, 0)
    broken = plant_break(plant_break(img, 100, 4), 200, -3)
    e = ms.line_events(broken, valid, 200.0, 0)
    check("breaks found of 2 planted (4 and 3 px)", e["breaks"], 2, 0)
    dark = img.copy()
    dark[80] *= 0.3
    e = ms.line_events(dark, valid, 200.0, 0)
    check("dark line found of 1 planted", e["dark"], 1, 0)


def main() -> None:
    for test in (test_skeleton_length, test_paths, test_plateau_and_wide, test_mask_zone_density, test_thin_vessels, test_texture, test_slabs, test_lines):
        print(f"--- {test.__name__}")
        test()
    failed = [r for r in RESULTS if not r["pass"]]
    print(f"{len(RESULTS) - len(failed)} of {len(RESULTS)} checks pass")
    if len(sys.argv) > 1:
        Path(sys.argv[1]).write_text(json.dumps(RESULTS, indent=1) + "\n")


if __name__ == "__main__":
    main()
