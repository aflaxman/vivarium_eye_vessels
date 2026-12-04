"""Tests of cont_measures.py on synthetic pictures whose answer is known.

    python test_cont_measures.py [OUT.json]

Every test prints what was measured beside what was built in. Pictures are built analytically (point
values at pixel centres): lines with a Gaussian cross-section (full width at half maximum 20 um, the
apparent width of a capillary on the three devices), a flat floor, noise.

Stated biases that the tests show and that are the same on real and rendered pictures:
- a line that ends shows its end half a width (10 um) beyond the end of its axis at a cut of half its
  brightness, so a run is longer and a gap shorter than the axis by one width (20 um);
- a crest on a pixel grid is up to 8 % longer than the line it follows;
- two parallel lines nearer than about 30 um give one crest (test "merge"): the tracer draws one
  line for two below that distance, whatever the picture.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cont_measures as cm

UM = 10.0
FWHM = 20.0
RESULTS: list[dict] = []


def check(name: str, measured: float, expected: float, tolerance: float, unit: str = "") -> None:
    ok = bool(np.isfinite(measured) and abs(measured - expected) <= tolerance)
    RESULTS.append({"test": name, "measured": float(measured), "expected": float(expected), "tolerance": float(tolerance), "unit": unit, "pass": ok})
    print(f"{'PASS' if ok else 'FAIL'}  {name}: measured {measured:.4g}, built in {expected:.4g} (tolerance {tolerance:.3g}) {unit}")


def note(name: str, value: float, unit: str = "") -> None:
    RESULTS.append({"test": name, "measured": float(value), "note": True, "unit": unit})
    print(f"NOTE  {name}: {value:.4g} {unit}")


def distance_to_segment(shape, a, b) -> np.ndarray:
    rr, cc = np.indices(shape, dtype=float)
    dr, dc = b[0] - a[0], b[1] - a[1]
    t = np.clip(((rr - a[0]) * dr + (cc - a[1]) * dc) / max(dr * dr + dc * dc, 1e-9), 0.0, 1.0)
    return np.hypot(rr - (a[0] + t * dr), cc - (a[1] + t * dc))


def line(shape, a, b, fwhm_um: float = FWHM, um: float = UM) -> np.ndarray:
    """A line from a to b (row, col in pixels), 1 on its axis, Gaussian across and beyond its ends."""
    d = distance_to_segment(shape, a, b) * um
    return np.exp(-0.5 * (d / (fwhm_um / 2.3548)) ** 2)


def dashes(shape, start, angle_deg: float, dash_um: float, gap_um: float, count: int) -> tuple[np.ndarray, float]:
    """Collinear dashes; returns the picture (maximum of the dashes) and the total length of the axes (um)."""
    u = np.array([np.sin(np.radians(angle_deg)), np.cos(np.radians(angle_deg))])
    img = np.zeros(shape)
    p = np.array(start, dtype=float)
    for _ in range(count):
        q = p + u * dash_um / UM
        img = np.maximum(img, line(shape, p, q))
        p = q + u * gap_um / UM
    return img, count * dash_um


def test_runs_and_gaps() -> None:
    shape = (260, 220)
    img = np.zeros(shape)
    rows_used = 0
    for k in range(6):  # six rows of dashes, 300 um apart, at 17 degrees
        d, _ = dashes(shape, (15 + 30 * k, 12), 17.0, 150.0, 60.0, 8)
        img = np.maximum(img, d)
        rows_used += 1
    img *= 150.0
    w = 250.0  # the lines peak at 0.6 W; a cut of 0.3 W is half their brightness
    region = np.ones(shape, dtype=bool)
    c = cm.crests(img, UM, region, w)
    st = cm.strands(c["crest"], c["brightness"])
    rg = cm.runs_and_gaps(st, c["brightness"], 0.3 * w, UM)
    inner = (rg["runs"] > 100.0) & (rg["runs"] < 260.0)  # whole dashes (some are cut by the frame)
    check("runs: length of a dash of 150 um at half brightness (axis + one width)", float(np.median(rg["runs"][inner])), 170.0, 12.0, "um")
    check("gaps: length of a gap of 60 um at half brightness (axis - one width)", float(np.median(rg["gaps"])), 40.0, 12.0, "um")
    check("gaps: brightness in the gap over the runs beside it (dark gap)", float(np.median(rg["gap_depths"])), 0.1, 0.12)
    ls = cm.line_set(c, 0.3 * w, region, UM, margin_px=6)
    check("free ends per mm of dashes of 170 um (2 per dash)", ls["ends_per_mm"], 2.0 / 0.170, 1.8, "per mm")
    ah = cm.ahead_of_ends(c, ls, UM)
    check("ahead of an end: line ahead within 80 um (gap 40 um; 14 of the 16 ends of a row have a dash ahead)", ah["ahead_within_80um"], 14.0 / 16.0, 0.06)
    note("ahead of an end: line ahead within 60 um (gap 40 um, on the pixel grid 30 to 55 um)", ah["ahead_within_60um"])
    check("ahead of an end: line ahead within 30 um (gap 40 um)", ah["ahead_within_30um"], 0.0, 0.08)
    check("ahead of an end: sideways control within 80 um (rows 300 um apart)", ah["side_within_80um"], 0.0, 0.03)
    check("ahead of an end: median gap to what lies ahead", ah["gap_ahead_median_um"], 40.0, 12.0, "um")


def test_beading() -> None:
    """A line whose brightness varies from pixel to pixel (log-normal, CV 0.3): the share of its length
    above a cut and the mean run must be those of the same series cut in one dimension."""
    rng = np.random.default_rng(5)
    shape = (120, 400)
    cv = 0.3
    sd = np.sqrt(np.log(1 + cv * cv))
    img = np.zeros(shape)
    series = []
    for k, r0 in enumerate(range(10, 111, 10)):
        x = np.exp(sd * rng.standard_normal(shape[1]) - 0.5 * sd * sd)
        series.append(x)
        img += line(shape, (r0, -20), (r0, shape[1] + 20)) * x[None, :]
    img *= 120.0
    w = 240.0  # mean brightness 0.5 W
    region = np.zeros(shape, dtype=bool)
    region[4:-4, 6:-6] = True
    c = cm.crests(img, UM, region, w)
    st = cm.strands(c["crest"], c["brightness"])
    kernel = np.exp(-0.5 * (np.arange(-3, 4) / 0.5) ** 2)
    kernel /= kernel.sum()
    centre_weight = float((np.exp(-0.5 * (np.arange(-3, 4) * UM / (FWHM / 2.3548)) ** 2) * kernel).sum())  # smoothing across the line too
    for cut in (0.35, 0.45):
        level = cut * w
        expected_on, expected_runs = [], []
        for x in series:
            b = np.convolve(x, kernel, mode="same")[6:-6] * 120.0 * centre_weight
            on = b >= level
            expected_on.append(on.mean())
            edges = np.flatnonzero(np.diff(np.r_[False, on, False].astype(np.int8)))
            expected_runs.extend((edges[1::2] - edges[::2]).tolist())
        rg = cm.runs_and_gaps(st, c["brightness"], level, UM)
        total_px = len(series) * (shape[1] - 12)
        check(f"beading: share of the line above the cut {cut} W", rg["runs"].sum() / UM / total_px, float(np.mean(expected_on)), 0.03)
        check(f"beading: mean run at the cut {cut} W", float(rg["runs"].mean()), float(np.mean(expected_runs)) * UM, 0.12 * float(np.mean(expected_runs)) * UM, "um")
    longest = max(len(p) for p in st)
    check("beading: a strand follows the beaded line from end to end", longest, shape[1] - 12, 3, "pixels")


def test_bead_length() -> None:
    """Beads of a known length along lines: the autocorrelation of the brightness along the strands
    must be that of the same series in one dimension."""
    rng = np.random.default_rng(21)
    shape = (120, 500)
    w = 240.0
    region = np.zeros(shape, dtype=bool)
    region[4:-4, 8:-8] = True
    kernel = np.exp(-0.5 * (np.arange(-3, 4) / 0.5) ** 2)
    kernel /= kernel.sum()
    for bead_sigma in (0.0, 1.5):
        img = np.zeros(shape)
        series = []
        for r0 in range(10, 111, 10):
            z = rng.standard_normal(shape[1] + 40)
            if bead_sigma > 0:
                z = ndi.gaussian_filter1d(z, bead_sigma, mode="wrap")
            z = z / z.std()
            x = np.exp(0.25 * z - 0.03)[20:-20]
            series.append(x)
            img += line(shape, (r0, -20), (r0, shape[1] + 20)) * x[None, :]
        img *= 120.0
        c = cm.crests(img, UM, region, w)
        st = cm.strands(c["crest"], c["brightness"])
        b = cm.beading(st, c["brightness"], w)
        expected = np.zeros(4)
        counts = 0
        for x in series:
            s1 = np.convolve(x, kernel, mode="same")[8:-8]
            rest = (s1 - np.convolve(s1, np.ones(9) / 9, mode="same"))[4:-4]
            for lag in range(4):
                expected[lag] += (rest[: len(rest) - lag] * rest[lag:]).sum()
        expected /= expected[0]
        name = "white along the line" if bead_sigma == 0 else "beads of SD 1.5 px (about 35 um wide)"
        check(f"beading, {name}: autocorrelation at 1 px", b["bead_r1"], float(expected[1]), 0.06)
        check(f"beading, {name}: autocorrelation at 2 px", b["bead_r2"], float(expected[2]), 0.06)
        note(f"beading, {name}: bead length (lag at which the autocorrelation is 0.2)", b.get("bead_length_px", float("nan")), "pixels")
        note(f"beading, {name}: bead CV", b["bead_cv"])


def test_noise_null() -> None:
    """A floor of speckle without any line: what the line measures give (the null)."""
    rng = np.random.default_rng(11)
    shape = (300, 300)
    w = 240.0
    floor = 0.12 * w * rng.gamma(4.0, 0.25, shape)  # mean 0.12 W, CV 0.5
    region = np.ones(shape, dtype=bool)
    m = cm.measure_bed(floor, UM, region, w)
    cuts = m["cuts"]
    check("noise alone: length of line at the cut 0.5 W", m["by_cut_length_mm_per_mm2"][cuts.index(0.5)], 0.0, 0.05, "mm/mm2")
    note("noise alone (mean 0.12 W, CV 0.5): length of line at the cut 0.2 W", m["by_cut_length_mm_per_mm2"][cuts.index(0.2)], "mm/mm2")
    note("noise alone: length of line at the cut 0.3 W", m["by_cut_length_mm_per_mm2"][cuts.index(0.3)], "mm/mm2")
    note("noise alone: crest pixels without any cut", m["crest_pixels_mm_per_mm2"], "mm/mm2")
    note("noise alone: closed share at the cut 0.2 W", m["cc_closed"][cuts.index(0.2)])
    check("noise alone: closed share at the cut 0.4 W", m["cc_closed"][cuts.index(0.4)], 0.0, 0.01)
    check("noise alone: floor level", m["floor_level"], 0.12 * 0.72, 0.02, "W")  # the 20th percentile of smoothed gamma noise lies at about 0.72 of its mean


def grid_picture(shape, pitch_px: int, um: float = UM) -> tuple[np.ndarray, int, int]:
    """A square net of lines one pixel wide; returns the binary net, the number of whole cells that do
    not touch the frame and the area of one cell in pixels."""
    net = np.zeros(shape, dtype=bool)
    net[pitch_px // 2 :: pitch_px, :] = True
    net[:, pitch_px // 2 :: pitch_px] = True
    lines_r = len(range(pitch_px // 2, shape[0], pitch_px))
    lines_c = len(range(pitch_px // 2, shape[1], pitch_px))
    return net, (lines_r - 1) * (lines_c - 1), (pitch_px - 1) ** 2


def test_closed_cells() -> None:
    shape = (200, 200)
    net, cells, cell_px = grid_picture(shape, 8)
    ground = int((~net).sum())
    expected = cells * cell_px / ground
    m = cm.closed_cells(net, UM)
    check("closed cells: square net, share of the ground in closed cells", m["share"], expected, 0.002)
    check("closed cells: number per mm2", m["per_mm2"], cells / (shape[0] * shape[1] * UM * UM * 1e-6), 1.0, "per mm2")
    check("closed cells: equivalent diameter of a cell of 70 x 70 um", m["median_diameter_um"], 2 * np.sqrt(cell_px * UM * UM / np.pi), 0.5, "um")
    # one pixel taken out of every wall
    broken = net.copy()
    broken[8 // 2 :: 8, 0::8] = False
    broken[0::8, 8 // 2 :: 8] = False
    m = cm.closed_cells(broken, UM)
    check("closed cells: the same net with a one-pixel gap in every wall", m["share"], 0.0, 0.002)
    m = cm.closed_cells(ndi.binary_closing(broken, structure=cm.EIGHT), UM)
    check("closed cells: after a closing with a 3 x 3 square", m["share"], expected, 0.03)
    # as a grey picture through the curves: lines at 0.6 W on a floor of 0.1 W with noise
    rng = np.random.default_rng(3)
    w = 250.0
    grey = np.where(ndi.binary_dilation(net), 0.6 * w, 0.1 * w) + rng.normal(0.0, 0.02 * w, shape)
    grey[0, 0] = w * 1.2
    curves = cm.closed_share_curves(grey, UM, w)
    thick, cells_t, _ = grid_picture(shape, 8)
    thick = ndi.binary_dilation(thick)
    exp_thick = cm.closed_cells(thick, UM)["share"]
    check("closed share curve: clean net of lines at 0.6 W, cut 0.4 W", curves["closed"][cm.CUTS.index(0.4)], exp_thick, 0.02)
    check("closed share curve: the cut of half closure lies between floor and line (0.1 and 0.6 W)", curves["cut_of_half_closed"], 0.55, 0.06, "W")
    check("closed share curve: nothing is closed above the lines (cut 0.7 W)", curves["closed"][cm.CUTS.index(0.7)], 0.0, 0.01)
    check("closed share curve: the rater's rule on the enlarged picture", curves["rater_rule"], exp_thick, 0.08)
    # beaded lines under the same cut: closure is lost with the beading, and a closing brings part back
    sd = np.sqrt(np.log(1 + 0.3**2))
    bead = np.exp(sd * rng.standard_normal(shape) - 0.5 * sd * sd)
    grey_b = np.where(ndi.binary_dilation(net), 0.5 * w * bead, 0.1 * w) + rng.normal(0.0, 0.02 * w, shape)
    curves_b = cm.closed_share_curves(grey_b, UM, w)
    note("closed share: lines 3 px wide at 0.5 W with pixel-wise beading of CV 0.3, cut 0.4 W", curves_b["closed"][cm.CUTS.index(0.4)])
    note("closed share: the same after a closing with a 3 x 3 square", curves_b["closed_close1"][cm.CUTS.index(0.4)])
    note("closed share: the same at the cut 0.25 W", curves_b["closed"][cm.CUTS.index(0.25)])


def test_free_ends() -> None:
    rng = np.random.default_rng(7)
    shape = (300, 300)
    img = np.zeros(shape)
    total = 0.0
    count = 0
    for r in range(30, 280, 40):  # separate segments that do not touch
        for q in range(20, 250, 110):
            length = rng.uniform(40.0, 80.0)
            angle = rng.uniform(-20.0, 20.0)
            a = (r, q)
            b = (r + length / UM * np.sin(np.radians(angle)), q + length / UM * np.cos(np.radians(angle)))
            img = np.maximum(img, line(shape, a, b))
            total += length + FWHM
            count += 1
    img *= 150.0
    w = 250.0
    region = np.ones(shape, dtype=bool)
    c = cm.crests(img, UM, region, w)
    ls = cm.line_set(c, 0.3 * w, region, UM)
    area = ls["area_mm2"]
    check("free ends: separate segments, ends per mm", ls["ends_per_mm"], 2 * count / (total * 1e-3), 0.1 * 2 * count / (total * 1e-3), "per mm")
    check("free ends: length of line per area", ls["length_mm_per_mm2"], total * 1e-3 / area, 0.08 * total * 1e-3 / area, "mm/mm2")
    check("free ends: no piece is longer than 300 um", ls["piece_share_over_300um"], 0.0, 0.001)
    check("separate segments: all of the length is islands", ls["share_in_islands"], 1.0, 0.001)
    # a closed net has none
    net, _, _ = grid_picture(shape, 8)
    grey = ndi.gaussian_filter(net.astype(float), FWHM / 2.3548 / UM) * 400.0
    c = cm.crests(grey, UM, region, w)
    ls = cm.line_set(c, 0.3 * w, region, UM, margin_px=6)
    check("free ends: a closed net of cells of 80 um", ls["ends_per_mm"], 0.0, 0.15, "per mm")
    check("free ends: a closed net hangs together in one piece", ls["largest_piece_share"], 1.0, 0.02)
    check("free ends: length of a net of pitch 80 um (25 mm/mm2)", ls["length_mm_per_mm2"], 25.0, 2.0, "mm/mm2")


def test_alignment() -> None:
    shape = (300, 300)
    w = 250.0
    region = np.ones(shape, dtype=bool)
    # parallel lines
    img = np.zeros(shape)
    for k in range(-60, 120, 5):
        a = (k * 1.0, 0.0)
        b = (k * 1.0 + 300 * np.tan(np.radians(30.0)), 300.0)
        img = np.maximum(img, line(shape, a, b))
    c = cm.crests(img * 150.0, UM, region, w)
    ls = cm.line_set(c, 0.3 * w, region, UM)
    al = cm.alignment(c, ls, UM, 300.0)
    check("alignment: parallel lines", al["alignment"], 1.0, 0.05)
    check("alignment between stretches: parallel lines", al["alignment_between"], 1.0, 0.05)
    sp = cm.spacing(c, ls, UM)
    check("spacing: parallel lines 5 px apart along the columns (43 um across)", sp["spacing_median_um"], 50.0 * np.cos(np.radians(30.0)), 5.0, "um")
    # a ladder: rails 60 um apart, rungs every 120 um
    img = np.zeros(shape)
    for r in range(6, 300, 6):
        img = np.maximum(img, line(shape, (r, -10), (r, 310)))
    rails_only = img.copy()
    k = 0
    for r in range(6, 294, 6):
        for q in range(6 + (k % 2) * 6, 300, 12):
            img = np.maximum(img, line(shape, (r, q), (r + 6, q)))
        k += 1
    c = cm.crests(img * 150.0, UM, region, w)
    ls = cm.line_set(c, 0.3 * w, region, UM, units=cm.strand_image(cm.strands(c["crest"], c["brightness"]), shape))
    al = cm.alignment(c, ls, UM, 300.0)
    c0 = cm.crests(rails_only * 150.0, UM, region, w)
    ls0 = cm.line_set(c0, 0.3 * w, region, UM)
    rung_share = 1.0 - ls0["length_mm_per_mm2"] / ls["length_mm_per_mm2"]
    note("ladder (rails 60 um apart, rungs every 120 um): share of the length that is rung", rung_share)
    check("ladder: all of the length lies between two forks (links)", ls["share_in_links"], 1.0, 0.06)
    note("alignment: ladder, plain", al["alignment"])
    note("alignment: ladder, between stretches", al["alignment_between"])
    # no order: segments of every direction
    rng = np.random.default_rng(2)
    img = np.zeros(shape)
    for _ in range(1500):
        a = rng.uniform(0, 300, 2)
        t = rng.uniform(0, np.pi)
        b = a + 8.0 * np.array([np.sin(t), np.cos(t)])
        img = np.maximum(img, line(shape, a, b))
    c = cm.crests(img * 150.0, UM, region, w)
    ls = cm.line_set(c, 0.3 * w, region, UM, units=cm.strand_image(cm.strands(c["crest"], c["brightness"]), shape))
    al = cm.alignment(c, ls, UM, 300.0)
    note("alignment, plain: segments of every direction, 300 um blocks (not zero: few stretches per block)", al["alignment"])
    note("alignment between stretches: segments of every direction (null; below zero because crossings at sharp angles merge)", al["alignment_between"])
    check("alignment between stretches: segments of every direction is near zero", al["alignment_between"], 0.0, 0.2)
    al150 = cm.alignment(c, ls, UM, 150.0)
    note("alignment, plain, in 150 um blocks: segments of every direction", al150["alignment"])
    note("alignment between stretches in 150 um blocks: segments of every direction (null)", al150["alignment_between"])


def test_comb() -> None:
    """A spine with teeth of 80 um every 100 um: the teeth are spurs, the spine between them links."""
    shape = (120, 300)
    w = 250.0
    img = line(shape, (60, -10), (60, 310))
    for q in range(15, 290, 10):
        img = np.maximum(img, line(shape, (60, q), (52, q)))
    region = np.zeros(shape, dtype=bool)
    region[10:-10, 10:-10] = True
    c = cm.crests(img * 150.0, UM, region, w)
    ls = cm.line_set(c, 0.3 * w, region, UM)
    # per 100 um of spine: 100 um of spine and a tooth whose crest is 80 um + half a width - the half width of the spine
    check("comb: share of the length in spurs (teeth of 80 um on 100 um of spine)", ls["share_in_spurs"], 0.44, 0.06)
    check("comb: share of the length in links", ls["share_in_links"], 0.56, 0.06)
    check("comb: free ends per mm (one per tooth)", ls["ends_per_mm"], 1.0 / 0.18, 0.8, "per mm")


def test_merge() -> None:
    """Two parallel lines: from which distance does the tracer draw two?"""
    shape = (80, 200)
    w = 250.0
    region = np.ones(shape, dtype=bool)
    first_two = float("nan")
    for gap_um in (20.0, 25.0, 30.0, 35.0, 40.0, 50.0):
        img = np.maximum(line(shape, (30.3, -10), (30.3, 210)), line(shape, (30.3 + gap_um / UM, -10), (30.3 + gap_um / UM, 210)))
        c = cm.crests(img * 150.0, UM, region, w)
        ls = cm.line_set(c, 0.3 * w, region, UM)
        lines_found = ls["length_mm_per_mm2"] * ls["area_mm2"] / (shape[1] * UM * 1e-3)
        note(f"merge: two lines {gap_um:g} um apart are drawn as", lines_found, "lines")
        if lines_found > 1.6 and not np.isfinite(first_two):
            first_two = gap_um
    check("merge: smallest distance at which two parallel lines give two crests", first_two, 30.0, 5.1, "um")


def test_floor() -> None:
    rng = np.random.default_rng(9)
    shape = (300, 300)
    w = 200.0
    noise = rng.normal(0.0, 6.0, shape)
    plain = 30.0 + noise
    img = plain.copy()
    for r in range(10, 300, 12):  # lines every 120 um on the floor
        img += line(shape, (r, -10), (r, 310)) * 100.0
    region = np.ones(shape, dtype=bool)
    f = cm.floor(img, region, w, UM)
    f0 = cm.floor(plain, region, w, UM)
    check("floor: level of a floor of 0.15 W with noise of 0.03 W under lines every 120 um", f["floor_level"], f0["floor_level"], 0.012, "W")
    check("floor: level of the plain floor (20th percentile of the smoothed noise)", f0["floor_level"], 0.15 - 0.84 * 0.03 * 0.8, 0.012, "W")
    check("floor: grain under lines against grain of the plain floor", f["floor_grain"] / f0["floor_grain"], 1.0, 0.15)
    note("floor: grain of white noise of SD 0.03 W, as measured", f0["floor_grain"], "W")
    salted = img.copy()
    spots = 150
    rows = rng.integers(5, 295, spots)
    cols = rng.integers(5, 295, spots)
    between = (rows % 12 > 4) & (rows % 12 < 9)  # between the lines
    salted[rows[between], cols[between]] = 0.6 * w
    n = int(between.sum())
    f = cm.floor(salted, region, w, UM)
    area = shape[0] * shape[1] * UM * UM * 1e-6
    check("floor: single bright pixels between the lines, per mm2 (cut 0.5 W)", f["specks_per_mm2_0.5"], n / area, 0.1 * n / area + 2, "per mm2")


def test_strands_through_crossings() -> None:
    shape = (200, 200)
    w = 250.0
    region = np.ones(shape, dtype=bool)
    img = np.maximum(line(shape, (100, 10), (100, 190)), line(shape, (22, 55), (178, 145)))  # two lines that cross at 60 degrees
    c = cm.crests(img * 150.0, UM, region, w)
    st = cm.strands(c["crest"], c["brightness"])
    rg = cm.runs_and_gaps(st, c["brightness"], 0.3 * w, UM)
    top2 = np.sort(rg["runs"])[-2:]
    check("strands: two lines of 1800 um that cross at 60 degrees are each followed through the crossing (the shorter of the two longest runs)", float(top2.min()), 1820.0, 150.0, "um")
    ls = cm.line_set(c, 0.3 * w, region, UM, margin_px=4)
    check("crossing at 60 degrees: free ends (the four ends of the two lines)", ls["ends_per_mm2"] * ls["area_mm2"], 4.0, 0.5, "ends")
    img = np.maximum(img, line(shape, (20, 20), (180, 180)))
    img = np.maximum(img, line(shape, (10, 100), (190, 100)))
    c = cm.crests(img * 150.0, UM, region, w)
    ls = cm.line_set(c, 0.3 * w, region, UM, margin_px=4)
    note("four lines through one point (angles down to 15 degrees): free ends found (8 are built in)", ls["ends_per_mm2"] * ls["area_mm2"], "ends")


def voronoi_net(shape, cells: int, seed: int) -> tuple[np.ndarray, list]:
    """A net of polygons (three lines meet at every junction, as capillaries do): Voronoi cells of
    relaxed random points, drawn as lines. Returns the picture (0 to 1) and the segments."""
    from scipy.spatial import Voronoi

    rng = np.random.default_rng(seed)
    pts = rng.uniform(-20, shape[0] + 20, (cells, 2))
    for _ in range(2):
        vor = Voronoi(pts)
        moved = []
        for i, reg in enumerate(vor.point_region):
            verts = vor.regions[reg]
            moved.append(pts[i] if (-1 in verts or len(verts) == 0) else vor.vertices[verts].mean(axis=0))
        pts = np.array(moved)
    vor = Voronoi(pts)
    segs = [(vor.vertices[a], vor.vertices[b]) for a, b in vor.ridge_vertices if a >= 0 and b >= 0 and max(np.abs(vor.vertices[a]).max(), np.abs(vor.vertices[b]).max()) < 2 * shape[0]]
    img = np.zeros(shape)
    for a, b in segs:
        img = np.maximum(img, line(shape, a, b))
    return img, segs


def length_inside(segs: list, lo: float, hi: float) -> float:
    total = 0.0
    for a, b in segs:
        length = float(np.hypot(*(b - a)))
        t = (np.arange(max(2, int(length * 20))) + 0.5) / max(2, int(length * 20))
        pr, pc = a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])
        total += length * float(np.mean((pr >= lo - 0.5) & (pr <= hi + 0.5) & (pc >= lo - 0.5) & (pc <= hi + 0.5)))
    return total


def test_polygon_net() -> None:
    """A closed net with junctions of three: no free end, one piece, the right length; then the same net
    with a share of its segments taken out (whole segments missing) and with dim beads (dots along lines)."""
    shape = (240, 240)
    w = 250.0
    img, segs = voronoi_net(shape, 260, 1)
    region = np.zeros(shape, dtype=bool)
    region[10:-10, 10:-10] = True
    true_mm = length_inside(segs, 14, shape[0] - 15) * UM * 1e-3
    c = cm.crests(img * 150.0, UM, region, w)
    ls = cm.line_set(c, 0.3 * w, region, UM, margin_px=4)
    check("polygon net: free ends per mm", ls["ends_per_mm"], 0.0, 0.1, "per mm")
    check("polygon net: one piece", ls["largest_piece_share"], 1.0, 0.01)
    check("polygon net: length per area (a crest on a grid is about 5 % longer)", ls["length_mm_per_mm2"], 1.05 * true_mm / ls["area_mm2"], 0.04 * true_mm / ls["area_mm2"], "mm/mm2")
    ls_s = cm.line_set(c, 0.3 * w, region, UM, margin_px=4, units=cm.strand_image(cm.strands(c["crest"], c["brightness"]), shape))
    al = cm.alignment(c, ls_s, UM, 300.0)
    note("polygon net (cells of about 170 um): alignment between stretches, 300 um blocks", al["alignment_between"])
    check("polygon net: share of the length between two forks (links)", ls["share_in_links"], 1.0, 0.03)
    # whole segments missing: every fourth segment taken out leaves two free ends each (unless a neighbour went too)
    rng = np.random.default_rng(4)
    keep = rng.random(len(segs)) >= 0.25
    part = np.zeros(shape)
    for (a, b), k in zip(segs, keep):
        if k:
            part = np.maximum(part, line(shape, a, b))
    c = cm.crests(part * 150.0, UM, region, w)
    ls = cm.line_set(c, 0.3 * w, region, UM, margin_px=4)
    ah = cm.ahead_of_ends(c, ls, UM)
    note("polygon net, a quarter of the segments taken out: free ends per mm", ls["ends_per_mm"], "per mm")
    note("the same: share of free ends with line ahead within 60 um", ah["ahead_within_60um"])
    note("the same: sideways control within 60 um", ah["side_within_60um"])
    check("whole segments missing: ends have no more line ahead than sideways (within 60 um)", ah["ahead_within_60um"] - ah["side_within_60um"], 0.0, 0.12)
    # dots along lines: dark stretches of 30 um every 100 um or so along every segment
    dotted = np.zeros(shape)
    cuts = 0
    for a, b in segs:
        length = float(np.hypot(*(b - a)))
        u = (b - a) / max(length, 1e-9)
        pos = rng.uniform(0.0, 8.0)
        start = 0.0
        while start < length:
            stop = min(length, pos)
            if stop > start:
                dotted = np.maximum(dotted, line(shape, a + u * start, a + u * stop))
            start = pos + 5.0  # a break of 50 um of axis: 30 um of dark at half brightness
            pos = start + rng.uniform(6.0, 14.0)
            cuts += 1
    c = cm.crests(dotted * 150.0, UM, region, w)
    ls = cm.line_set(c, 0.3 * w, region, UM, margin_px=4)
    ah = cm.ahead_of_ends(c, ls, UM)
    note("polygon net with breaks of 30 um along every line: free ends per mm", ls["ends_per_mm"], "per mm")
    note("dots along lines: share of free ends with line ahead within 60 um", ah["ahead_within_60um"])
    note("the same: sideways control within 60 um", ah["side_within_60um"])
    check("dots along lines: ends have much more line ahead than sideways (within 60 um)", float(ah["ahead_within_60um"] - ah["side_within_60um"] > 0.4), 1.0, 0.0)
    check("dots along lines: median gap to what lies ahead", ah["gap_ahead_median_um"], 30.0, 12.0, "um")


def main() -> None:
    for test in (test_runs_and_gaps, test_beading, test_bead_length, test_noise_null, test_closed_cells, test_free_ends, test_alignment, test_comb, test_merge, test_floor, test_strands_through_crossings, test_polygon_net):
        print(f"--- {test.__name__}")
        test()
    failed = [r for r in RESULTS if not r.get("note") and not r["pass"]]
    print(f"\n{len([r for r in RESULTS if not r.get('note')]) - len(failed)} of {len([r for r in RESULTS if not r.get('note')])} checks pass; {len([r for r in RESULTS if r.get('note')])} notes")
    if len(sys.argv) > 1:
        Path(sys.argv[1]).write_text(json.dumps(RESULTS, indent=1) + "\n")
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
