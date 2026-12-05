"""The measures at equal length of line: each reads what was built into a synthetic
picture, they are the measures that real pictures were read with, and nothing in them can
tell a real picture from a rendered one.

A synthetic picture is built analytically (point values at pixel centres) from lines with
a Gaussian cross-section whose full width at half maximum is 20 um, the apparent width
of a capillary, on a flat floor, with noise where a test says so. The first part holds
the 58 checks of the measures on such pictures. Their tolerances allow for the stated
biases of the readings, which are the same for real and rendered pictures:

- a line that ends shows its end half a width (10 um) beyond the end of its axis at a cut
  of half its brightness, so a run is longer and a gap shorter than the axis by one width;
- a crest on a grid of pixels is up to 8 % longer than the line it follows;
- two parallel lines nearer than about 30 um give one crest.

After them: a planted net with meshes of 80 um whose walls have brightnesses of their
own, which has to return what the graph of its walls says at the cut for 15 mm of line
per mm2; what reading at equal length is for; the door, what it refuses and what it gives
for a picture without anything in it; numbers of one synthetic scan that are held as
they were when real pictures were read (``REFERENCE_NUMBERS``); the region of a scan; the
tracer; the limits of the measures on planted nets; small sets of lines drawn by hand;
and the rules of the module.
"""

from __future__ import annotations

import ast
import functools
import hashlib
import inspect
import json
from collections.abc import Callable, Iterator, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import pytest
from scipy import ndimage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import Voronoi
from scipy.special import erf

from vivarium_eye_vessels.vnv import octa_continuity as oc
from vivarium_eye_vessels.vnv import octa_measures as om

UM = 10.0
FWHM = 20.0
# The white of the planted nets: the grey of a bar along their upper frame.
WHITE = 240.0
# A scan of 3 mm on 304 pixels a side.
SCAN_UM = 3000.0 / 304


@pytest.fixture(autouse=True)
def numpy_raises() -> Iterator[None]:
    """Every test runs with numpy set as Vivarium sets it for the whole process: to raise
    where it would otherwise warn. The measures have to give their numbers all the same."""
    with np.errstate(all="raise"):
        yield


# ----------------------------------------------------------------------------
# synthetic pictures
# ----------------------------------------------------------------------------
def distance_to_segment(
    shape: tuple[int, int], a: Sequence[float], b: Sequence[float]
) -> np.ndarray:
    """Distance in pixels of every pixel centre to the segment from a to b; points are
    (row, column)."""
    rr, cc = np.indices(shape, dtype=float)
    dr, dc = b[0] - a[0], b[1] - a[1]
    t = np.clip(
        ((rr - a[0]) * dr + (cc - a[1]) * dc) / max(dr * dr + dc * dc, 1e-9), 0.0, 1.0
    )
    return np.hypot(rr - (a[0] + t * dr), cc - (a[1] + t * dc))


def line(
    shape: tuple[int, int],
    a: Sequence[float],
    b: Sequence[float],
    fwhm_um: float = FWHM,
    um: float = UM,
) -> np.ndarray:
    """A line from a to b: 1 on its axis, Gaussian across it and beyond its ends."""
    d = distance_to_segment(shape, a, b) * um
    with np.errstate(under="ignore"):  # far from the line the profile is 0
        return np.exp(-0.5 * (d / (fwhm_um / 2.3548)) ** 2)


def dashes(
    shape: tuple[int, int],
    start: Sequence[float],
    angle_deg: float,
    dash_um: float,
    gap_um: float,
    count: int,
) -> np.ndarray:
    """Dashes on one straight line, as the largest of their profiles."""
    u = np.array([np.sin(np.radians(angle_deg)), np.cos(np.radians(angle_deg))])
    img = np.zeros(shape)
    p = np.array(start, dtype=float)
    for _ in range(count):
        q = p + u * dash_um / UM
        img = np.maximum(img, line(shape, p, q))
        p = q + u * gap_um / UM
    return img


def square_net(shape: tuple[int, int], pitch_px: int) -> tuple[np.ndarray, int, int]:
    """A square net of lines one pixel wide: the net, the number of its whole cells, which
    do not touch the frame, and the area of one cell in pixels."""
    net = np.zeros(shape, dtype=bool)
    net[pitch_px // 2 :: pitch_px, :] = True
    net[:, pitch_px // 2 :: pitch_px] = True
    lines_r = len(range(pitch_px // 2, shape[0], pitch_px))
    lines_c = len(range(pitch_px // 2, shape[1], pitch_px))
    return net, (lines_r - 1) * (lines_c - 1), (pitch_px - 1) ** 2


def polygon_net(
    shape: tuple[int, int], cells: int, seed: int
) -> tuple[np.ndarray, list[tuple[np.ndarray, np.ndarray]]]:
    """A net of polygons, three lines to a junction as capillaries have it: the cells of
    Voronoi about points that were moved to the middles of their cells twice, drawn as
    lines. The picture (0 to 1) and the segments."""
    rng = np.random.default_rng(seed)
    points = rng.uniform(-20, shape[0] + 20, (cells, 2))
    for _ in range(2):
        cut = Voronoi(points)
        moved = []
        for number, region in enumerate(cut.point_region):
            corners = cut.regions[region]
            open_cell = -1 in corners or len(corners) == 0
            moved.append(points[number] if open_cell else cut.vertices[corners].mean(axis=0))
        points = np.array(moved)
    cut = Voronoi(points)
    segments = [
        (cut.vertices[a], cut.vertices[b])
        for a, b in cut.ridge_vertices
        if a >= 0
        and b >= 0
        and max(np.abs(cut.vertices[a]).max(), np.abs(cut.vertices[b]).max()) < 2 * shape[0]
    ]
    img = np.zeros(shape)
    for a, b in segments:
        img = np.maximum(img, line(shape, a, b))
    return img, segments


def length_inside(
    segments: Sequence[tuple[np.ndarray, np.ndarray]], lo: float, hi: float
) -> float:
    """The length in pixels of the parts of segments that lie in a square."""
    total = 0.0
    for a, b in segments:
        length = float(np.hypot(*(b - a)))
        steps = max(2, int(length * 20))
        t = (np.arange(steps) + 0.5) / steps
        pr, pc = a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])
        inside = (pr >= lo - 0.5) & (pr <= hi + 0.5) & (pc >= lo - 0.5) & (pc <= hi + 0.5)
        total += length * float(np.mean(inside))
    return total


# ----------------------------------------------------------------------------
# the 58 checks on pictures whose answer is known
# ----------------------------------------------------------------------------
@dataclass(frozen=True)
class Check:
    """What was measured beside what was built in."""

    name: str
    measured: float
    built_in: float
    tolerance: float
    unit: str = ""

    @property
    def passes(self) -> bool:
        return bool(
            np.isfinite(self.measured)
            and abs(self.measured - self.built_in) <= self.tolerance
        )

    def __str__(self) -> str:
        return (
            f"{self.name}: measured {self.measured:.4g}, built in {self.built_in:.4g} "
            f"(tolerance {self.tolerance:.3g}) {self.unit}"
        )


def checks_of_runs_and_gaps() -> list[Check]:
    shape = (260, 220)
    img = np.zeros(shape)
    for k in range(6):  # six rows of dashes, 300 um apart, at 17 degrees
        img = np.maximum(img, dashes(shape, (15 + 30 * k, 12), 17.0, 150.0, 60.0, 8))
    img *= 150.0
    w = 250.0  # the lines peak at 0.6 W: a cut of 0.3 W is half their brightness
    region = np.ones(shape, dtype=bool)
    crest = oc.crests(img, UM, region, w)
    strands = oc.strands(crest["crest"], crest["brightness"])
    found = oc.runs_and_gaps(strands, crest["brightness"], 0.3 * w, UM)
    whole = (found["runs"] > 100.0) & (found["runs"] < 260.0)  # the frame cuts some
    lines = oc.line_set(crest, 0.3 * w, region, UM, margin_px=6)
    ahead = oc.ahead_of_ends(crest, lines, UM)
    return [
        Check(
            "runs: length of a dash of 150 um at half brightness (axis + one width)",
            float(np.median(found["runs"][whole])),
            170.0,
            12.0,
            "um",
        ),
        Check(
            "gaps: length of a gap of 60 um at half brightness (axis - one width)",
            float(np.median(found["gaps"])),
            40.0,
            12.0,
            "um",
        ),
        Check(
            "gaps: brightness in the gap over the runs beside it (dark gap)",
            float(np.median(found["gap_depths"])),
            0.1,
            0.12,
        ),
        Check(
            "free ends per mm of dashes of 170 um (2 per dash)",
            lines["ends_per_mm"],
            2.0 / 0.170,
            1.8,
            "per mm",
        ),
        Check(
            "ahead of an end: line ahead within 80 um (gap 40 um; 14 of the 16 ends of a "
            "row have a dash ahead)",
            ahead["ahead_within_80um"],
            14.0 / 16.0,
            0.06,
        ),
        Check(
            "ahead of an end: line ahead within 30 um (gap 40 um)",
            ahead["ahead_within_30um"],
            0.0,
            0.08,
        ),
        Check(
            "ahead of an end: sideways control within 80 um (rows 300 um apart)",
            ahead["side_within_80um"],
            0.0,
            0.03,
        ),
        Check(
            "ahead of an end: median gap to what lies ahead",
            ahead["gap_ahead_median_um"],
            40.0,
            12.0,
            "um",
        ),
    ]


def half_pixel_kernel() -> np.ndarray:
    """The Gaussian of half a pixel with which the brightness of a crest is read, over
    seven pixels."""
    kernel = np.exp(-0.5 * (np.arange(-3, 4) / 0.5) ** 2)
    return kernel / kernel.sum()


def checks_of_beading() -> list[Check]:
    """Lines whose brightness varies from pixel to pixel (log-normal, CV 0.3): the share of
    their length above a cut and the mean run have to be those of the same series cut in
    one dimension."""
    rng = np.random.default_rng(5)
    shape = (120, 400)
    sd = np.sqrt(np.log(1 + 0.3 * 0.3))
    img = np.zeros(shape)
    series = []
    for r0 in range(10, 111, 10):
        x = np.exp(sd * rng.standard_normal(shape[1]) - 0.5 * sd * sd)
        series.append(x)
        img += line(shape, (r0, -20), (r0, shape[1] + 20)) * x[None, :]
    img *= 120.0
    w = 240.0  # a mean brightness of 0.5 W
    region = np.zeros(shape, dtype=bool)
    region[4:-4, 6:-6] = True
    crest = oc.crests(img, UM, region, w)
    strands = oc.strands(crest["crest"], crest["brightness"])
    kernel = half_pixel_kernel()
    # the smoothing acts across the line as well
    across = np.exp(-0.5 * (np.arange(-3, 4) * UM / (FWHM / 2.3548)) ** 2)
    centre_weight = float((across * kernel).sum())
    checks = []
    for cut in (0.35, 0.45):
        level = cut * w
        expected_on, expected_runs = [], []
        for x in series:
            b = np.convolve(x, kernel, mode="same")[6:-6] * 120.0 * centre_weight
            on = b >= level
            expected_on.append(on.mean())
            edges = np.flatnonzero(np.diff(np.r_[False, on, False].astype(np.int8)))
            expected_runs.extend((edges[1::2] - edges[::2]).tolist())
        found = oc.runs_and_gaps(strands, crest["brightness"], level, UM)
        total_px = len(series) * (shape[1] - 12)
        mean_run = float(np.mean(expected_runs)) * UM
        checks += [
            Check(
                f"beading: share of the line above the cut {cut} W",
                found["runs"].sum() / UM / total_px,
                float(np.mean(expected_on)),
                0.03,
            ),
            Check(
                f"beading: mean run at the cut {cut} W",
                float(found["runs"].mean()),
                mean_run,
                0.12 * mean_run,
                "um",
            ),
        ]
    checks.append(
        Check(
            "beading: a strand follows the beaded line from end to end",
            max(len(path) for path in strands),
            shape[1] - 12,
            3,
            "pixels",
        )
    )
    return checks


def checks_of_the_bead_length() -> list[Check]:
    """Beads of a known length along lines: the autocorrelation of the brightness along
    the strands has to be that of the same series in one dimension."""
    rng = np.random.default_rng(21)
    shape = (120, 500)
    w = 240.0
    region = np.zeros(shape, dtype=bool)
    region[4:-4, 8:-8] = True
    kernel = half_pixel_kernel()
    checks = []
    for bead_sigma in (0.0, 1.5):
        img = np.zeros(shape)
        series = []
        for r0 in range(10, 111, 10):
            z = rng.standard_normal(shape[1] + 40)
            if bead_sigma > 0:
                z = ndimage.gaussian_filter1d(z, bead_sigma, mode="wrap")
            z = z / z.std()
            x = np.exp(0.25 * z - 0.03)[20:-20]
            series.append(x)
            img += line(shape, (r0, -20), (r0, shape[1] + 20)) * x[None, :]
        img *= 120.0
        crest = oc.crests(img, UM, region, w)
        strands = oc.strands(crest["crest"], crest["brightness"])
        found = oc.beading(strands, crest["brightness"], w)
        expected = np.zeros(4)
        for x in series:
            smooth = np.convolve(x, kernel, mode="same")[8:-8]
            rest = (smooth - np.convolve(smooth, np.ones(9) / 9, mode="same"))[4:-4]
            for lag in range(4):
                expected[lag] += (rest[: len(rest) - lag] * rest[lag:]).sum()
        expected /= expected[0]
        name = (
            "white along the line"
            if bead_sigma == 0
            else "beads of SD 1.5 px (about 35 um wide)"
        )
        checks += [
            Check(
                f"beading, {name}: autocorrelation at 1 px",
                found["bead_r1"],
                float(expected[1]),
                0.06,
            ),
            Check(
                f"beading, {name}: autocorrelation at 2 px",
                found["bead_r2"],
                float(expected[2]),
                0.06,
            ),
        ]
    return checks


def checks_of_noise_alone() -> list[Check]:
    """A floor of speckle without any line: what the measures of lines give of nothing."""
    rng = np.random.default_rng(11)
    shape = (300, 300)
    w = 240.0
    noise = 0.12 * w * rng.gamma(4.0, 0.25, shape)  # mean 0.12 W, CV 0.5
    region = np.ones(shape, dtype=bool)
    crest = oc.crests(noise, UM, region, w)
    units = oc.strand_image(oc.strands(crest["crest"], crest["brightness"]), shape)
    return [
        Check(
            "noise alone: length of line at the cut 0.5 W",
            oc.line_set(crest, 0.5 * w, region, UM, units=units)["length_mm_per_mm2"],
            0.0,
            0.05,
            "mm/mm2",
        ),
        Check(
            "noise alone: closed share at the cut 0.4 W",
            oc.closed_cells(noise >= 0.4 * w, UM)["share"],
            0.0,
            0.01,
        ),
        # the 20th percentile of smoothed gamma noise lies at about 0.72 of its mean
        Check(
            "noise alone: floor level",
            oc.floor_measures(noise, region, w, UM)["floor_level"],
            0.12 * 0.72,
            0.02,
            "W",
        ),
    ]


def checks_of_closed_cells() -> list[Check]:
    shape = (200, 200)
    net, cells, cell_px = square_net(shape, 8)
    expected = cells * cell_px / int((~net).sum())
    found = oc.closed_cells(net, UM)
    checks = [
        Check(
            "closed cells: square net, share of the ground in closed cells",
            found["share"],
            expected,
            0.002,
        ),
        Check(
            "closed cells: number per mm2",
            found["per_mm2"],
            cells / (shape[0] * shape[1] * UM * UM * 1e-6),
            1.0,
            "per mm2",
        ),
        Check(
            "closed cells: equivalent diameter of a cell of 70 x 70 um",
            found["median_diameter_um"],
            2 * np.sqrt(cell_px * UM * UM / np.pi),
            0.5,
            "um",
        ),
    ]
    broken = net.copy()  # one pixel taken out of every wall
    broken[8 // 2 :: 8, 0::8] = False
    broken[0::8, 8 // 2 :: 8] = False
    closing = ndimage.binary_closing(broken, structure=oc.EIGHT)
    checks += [
        Check(
            "closed cells: the same net with a one-pixel gap in every wall",
            oc.closed_cells(broken, UM)["share"],
            0.0,
            0.002,
        ),
        Check(
            "closed cells: after a closing with a 3 x 3 square",
            oc.closed_cells(closing, UM)["share"],
            expected,
            0.03,
        ),
    ]
    # as a grey picture through the curves: lines at 0.6 W on a floor of 0.1 W with noise
    rng = np.random.default_rng(3)
    w = 250.0
    thick = ndimage.binary_dilation(net)
    grey = np.where(thick, 0.6 * w, 0.1 * w) + rng.normal(0.0, 0.02 * w, shape)
    grey[0, 0] = w * 1.2
    curves = oc.closed_share_curves(grey, UM, w)
    of_the_thick_net = oc.closed_cells(thick, UM)["share"]
    checks += [
        Check(
            "closed share curve: clean net of lines at 0.6 W, cut 0.4 W",
            curves["closed"][oc.CURVE_CUTS.index(0.4)],
            of_the_thick_net,
            0.02,
        ),
        Check(
            "closed share curve: the cut of half closure lies between floor and line (0.1 "
            "and 0.6 W)",
            curves["cut_of_half_closed"],
            0.55,
            0.06,
            "W",
        ),
        Check(
            "closed share curve: nothing is closed above the lines (cut 0.7 W)",
            curves["closed"][oc.CURVE_CUTS.index(0.7)],
            0.0,
            0.01,
        ),
        Check(
            "closed share of the picture enlarged twice, at 0.4 of its white",
            curves["enlarged_closed"],
            of_the_thick_net,
            0.08,
        ),
    ]
    return checks


def checks_of_free_ends() -> list[Check]:
    rng = np.random.default_rng(7)
    shape = (300, 300)
    img = np.zeros(shape)
    total, count = 0.0, 0
    for r in range(30, 280, 40):  # separate segments that do not touch
        for q in range(20, 250, 110):
            length = rng.uniform(40.0, 80.0)
            angle = rng.uniform(-20.0, 20.0)
            end = (
                r + length / UM * np.sin(np.radians(angle)),
                q + length / UM * np.cos(np.radians(angle)),
            )
            img = np.maximum(img, line(shape, (r, q), end))
            total += length + FWHM
            count += 1
    img *= 150.0
    w = 250.0
    region = np.ones(shape, dtype=bool)
    lines = oc.line_set(oc.crests(img, UM, region, w), 0.3 * w, region, UM)
    ends_per_mm = 2 * count / (total * 1e-3)
    length_per_area = total * 1e-3 / lines["area_mm2"]
    checks = [
        Check(
            "free ends: separate segments, ends per mm",
            lines["ends_per_mm"],
            ends_per_mm,
            0.1 * 2 * count / (total * 1e-3),
            "per mm",
        ),
        Check(
            "free ends: length of line per area",
            lines["length_mm_per_mm2"],
            length_per_area,
            0.08 * total * 1e-3 / lines["area_mm2"],
            "mm/mm2",
        ),
        Check(
            "free ends: no piece is longer than 300 um",
            lines["piece_share_over_300um"],
            0.0,
            0.001,
        ),
        Check(
            "separate segments: all of the length is islands",
            lines["share_in_islands"],
            1.0,
            0.001,
        ),
    ]
    # a closed net has none
    net, _, _ = square_net(shape, 8)
    grey = ndimage.gaussian_filter(net.astype(float), FWHM / 2.3548 / UM) * 400.0
    lines = oc.line_set(oc.crests(grey, UM, region, w), 0.3 * w, region, UM, margin_px=6)
    checks += [
        Check(
            "free ends: a closed net of cells of 80 um",
            lines["ends_per_mm"],
            0.0,
            0.15,
            "per mm",
        ),
        Check(
            "free ends: a closed net hangs together in one piece",
            lines["largest_piece_share"],
            1.0,
            0.02,
        ),
        Check(
            "free ends: length of a net of pitch 80 um (25 mm/mm2)",
            lines["length_mm_per_mm2"],
            25.0,
            2.0,
            "mm/mm2",
        ),
    ]
    return checks


def checks_of_alignment() -> list[Check]:
    shape = (300, 300)
    w = 250.0
    region = np.ones(shape, dtype=bool)
    img = np.zeros(shape)  # parallel lines
    for k in range(-60, 120, 5):
        end = (k * 1.0 + 300 * np.tan(np.radians(30.0)), 300.0)
        img = np.maximum(img, line(shape, (k * 1.0, 0.0), end))
    crest = oc.crests(img * 150.0, UM, region, w)
    lines = oc.line_set(crest, 0.3 * w, region, UM)
    along = oc.alignment(crest, lines, UM, 300.0)
    checks = [
        Check("alignment: parallel lines", along["alignment"], 1.0, 0.05),
        Check(
            "alignment between stretches: parallel lines",
            along["alignment_between"],
            1.0,
            0.05,
        ),
        Check(
            "spacing: parallel lines 5 px apart along the columns (43 um across)",
            oc.spacing(crest, lines, UM)["spacing_median_um"],
            50.0 * np.cos(np.radians(30.0)),
            5.0,
            "um",
        ),
    ]
    # a ladder: rails 60 um apart, rungs every 120 um
    img = np.zeros(shape)
    for r in range(6, 300, 6):
        img = np.maximum(img, line(shape, (r, -10), (r, 310)))
    for k, r in enumerate(range(6, 294, 6)):
        for q in range(6 + (k % 2) * 6, 300, 12):
            img = np.maximum(img, line(shape, (r, q), (r + 6, q)))
    crest = oc.crests(img * 150.0, UM, region, w)
    units = oc.strand_image(oc.strands(crest["crest"], crest["brightness"]), shape)
    lines = oc.line_set(crest, 0.3 * w, region, UM, units=units)
    checks.append(
        Check(
            "ladder: all of the length lies between two forks (links)",
            lines["share_in_links"],
            1.0,
            0.06,
        )
    )
    # no order: segments of every direction
    rng = np.random.default_rng(2)
    img = np.zeros(shape)
    for _ in range(1500):
        a = rng.uniform(0, 300, 2)
        t = rng.uniform(0, np.pi)
        img = np.maximum(img, line(shape, a, a + 8.0 * np.array([np.sin(t), np.cos(t)])))
    crest = oc.crests(img * 150.0, UM, region, w)
    units = oc.strand_image(oc.strands(crest["crest"], crest["brightness"]), shape)
    lines = oc.line_set(crest, 0.3 * w, region, UM, units=units)
    checks.append(
        Check(
            "alignment between stretches: segments of every direction is near zero",
            oc.alignment(crest, lines, UM, 300.0)["alignment_between"],
            0.0,
            0.2,
        )
    )
    return checks


def checks_of_a_comb() -> list[Check]:
    """A spine with teeth of 80 um every 100 um: the teeth are spurs, the spine between
    them links."""
    shape = (120, 300)
    w = 250.0
    img = line(shape, (60, -10), (60, 310))
    for q in range(15, 290, 10):
        img = np.maximum(img, line(shape, (60, q), (52, q)))
    region = np.zeros(shape, dtype=bool)
    region[10:-10, 10:-10] = True
    lines = oc.line_set(oc.crests(img * 150.0, UM, region, w), 0.3 * w, region, UM)
    # per 100 um of spine: 100 um of spine and a tooth whose crest is 80 um and half a
    # width, less the half width of the spine
    return [
        Check(
            "comb: share of the length in spurs (teeth of 80 um on 100 um of spine)",
            lines["share_in_spurs"],
            0.44,
            0.06,
        ),
        Check("comb: share of the length in links", lines["share_in_links"], 0.56, 0.06),
        Check(
            "comb: free ends per mm (one per tooth)",
            lines["ends_per_mm"],
            1.0 / 0.18,
            0.8,
            "per mm",
        ),
    ]


def checks_of_merging_lines() -> list[Check]:
    """Two parallel lines: from which distance on are two crests found?"""
    shape = (80, 200)
    w = 250.0
    region = np.ones(shape, dtype=bool)
    first_two = float("nan")
    for apart_um in (20.0, 25.0, 30.0, 35.0, 40.0, 50.0):
        other = 30.3 + apart_um / UM
        img = np.maximum(
            line(shape, (30.3, -10), (30.3, 210)), line(shape, (other, -10), (other, 210))
        )
        lines = oc.line_set(oc.crests(img * 150.0, UM, region, w), 0.3 * w, region, UM)
        found = lines["length_mm_per_mm2"] * lines["area_mm2"] / (shape[1] * UM * 1e-3)
        if found > 1.6 and not np.isfinite(first_two):
            first_two = apart_um
    return [
        Check(
            "merge: smallest distance at which two parallel lines give two crests",
            first_two,
            30.0,
            5.1,
            "um",
        )
    ]


def checks_of_the_floor() -> list[Check]:
    rng = np.random.default_rng(9)
    shape = (300, 300)
    w = 200.0
    plain = 30.0 + rng.normal(0.0, 6.0, shape)
    img = plain.copy()
    for r in range(10, 300, 12):  # lines every 120 um on the floor
        img += line(shape, (r, -10), (r, 310)) * 100.0
    region = np.ones(shape, dtype=bool)
    under_lines = oc.floor_measures(img, region, w, UM)
    alone = oc.floor_measures(plain, region, w, UM)
    salted = img.copy()
    rows = rng.integers(5, 295, 150)
    cols = rng.integers(5, 295, 150)
    between = (rows % 12 > 4) & (rows % 12 < 9)  # between the lines
    salted[rows[between], cols[between]] = 0.6 * w
    specks = int(between.sum()) / (shape[0] * shape[1] * UM * UM * 1e-6)
    return [
        Check(
            "floor: level of a floor of 0.15 W with noise of 0.03 W under lines every "
            "120 um",
            under_lines["floor_level"],
            alone["floor_level"],
            0.012,
            "W",
        ),
        Check(
            "floor: level of the plain floor (20th percentile of the smoothed noise)",
            alone["floor_level"],
            0.15 - 0.84 * 0.03 * 0.8,
            0.012,
            "W",
        ),
        Check(
            "floor: grain under lines against grain of the plain floor",
            under_lines["floor_grain"] / alone["floor_grain"],
            1.0,
            0.15,
        ),
        Check(
            "floor: single bright pixels between the lines, per mm2 (cut 0.5 W)",
            oc.floor_measures(salted, region, w, UM)["specks_per_mm2_0.5"],
            specks,
            0.1 * specks + 2,
            "per mm2",
        ),
    ]


def checks_of_strands_through_crossings() -> list[Check]:
    shape = (200, 200)
    w = 250.0
    region = np.ones(shape, dtype=bool)
    # two lines that cross at 60 degrees
    img = np.maximum(line(shape, (100, 10), (100, 190)), line(shape, (22, 55), (178, 145)))
    crest = oc.crests(img * 150.0, UM, region, w)
    strands = oc.strands(crest["crest"], crest["brightness"])
    runs = oc.runs_and_gaps(strands, crest["brightness"], 0.3 * w, UM)["runs"]
    lines = oc.line_set(crest, 0.3 * w, region, UM, margin_px=4)
    return [
        Check(
            "strands: two lines of 1800 um that cross at 60 degrees are each followed "
            "through the crossing (the shorter of the two longest runs)",
            float(np.sort(runs)[-2:].min()),
            1820.0,
            150.0,
            "um",
        ),
        Check(
            "crossing at 60 degrees: free ends (the four ends of the two lines)",
            lines["ends_per_mm2"] * lines["area_mm2"],
            4.0,
            0.5,
            "ends",
        ),
    ]


def checks_of_a_polygon_net() -> list[Check]:
    """A closed net with junctions of three: no free end, one piece, the right length;
    then the same net with a quarter of its segments taken out, and with dark stretches
    along every line."""
    shape = (240, 240)
    w = 250.0
    img, segments = polygon_net(shape, 260, 1)
    region = np.zeros(shape, dtype=bool)
    region[10:-10, 10:-10] = True
    true_mm = length_inside(segments, 14, shape[0] - 15) * UM * 1e-3
    crest = oc.crests(img * 150.0, UM, region, w)
    lines = oc.line_set(crest, 0.3 * w, region, UM, margin_px=4)
    length_per_area = true_mm / lines["area_mm2"]
    checks = [
        Check("polygon net: free ends per mm", lines["ends_per_mm"], 0.0, 0.1, "per mm"),
        Check("polygon net: one piece", lines["largest_piece_share"], 1.0, 0.01),
        Check(
            "polygon net: length per area (a crest on a grid is about 5 % longer)",
            lines["length_mm_per_mm2"],
            1.05 * length_per_area,
            0.04 * length_per_area,
            "mm/mm2",
        ),
        Check(
            "polygon net: share of the length between two forks (links)",
            lines["share_in_links"],
            1.0,
            0.03,
        ),
    ]
    # whole segments missing: an end there has no more line ahead of it than beside it
    rng = np.random.default_rng(4)
    kept = rng.random(len(segments)) >= 0.25
    part = np.zeros(shape)
    for (a, b), keep in zip(segments, kept):
        if keep:
            part = np.maximum(part, line(shape, a, b))
    crest = oc.crests(part * 150.0, UM, region, w)
    ahead = oc.ahead_of_ends(crest, oc.line_set(crest, 0.3 * w, region, UM, margin_px=4), UM)
    checks.append(
        Check(
            "whole segments missing: ends have no more line ahead than sideways (within "
            "60 um)",
            ahead["ahead_within_60um"] - ahead["side_within_60um"],
            0.0,
            0.12,
        )
    )
    # dots along lines: dark stretches of 30 um every 100 um or so along every segment
    dotted = np.zeros(shape)
    for a, b in segments:
        length = float(np.hypot(*(b - a)))
        u = (b - a) / max(length, 1e-9)
        pos = rng.uniform(0.0, 8.0)
        start = 0.0
        while start < length:
            stop = min(length, pos)
            if stop > start:
                dotted = np.maximum(dotted, line(shape, a + u * start, a + u * stop))
            start = pos + 5.0  # 50 um of axis are missing: 30 um are dark at half brightness
            pos = start + rng.uniform(6.0, 14.0)
    crest = oc.crests(dotted * 150.0, UM, region, w)
    ahead = oc.ahead_of_ends(crest, oc.line_set(crest, 0.3 * w, region, UM, margin_px=4), UM)
    more_ahead = ahead["ahead_within_60um"] - ahead["side_within_60um"] > 0.4
    checks += [
        Check(
            "dots along lines: ends have much more line ahead than sideways (within 60 um)",
            float(more_ahead),
            1.0,
            0.0,
        ),
        Check(
            "dots along lines: median gap to what lies ahead",
            ahead["gap_ahead_median_um"],
            30.0,
            12.0,
            "um",
        ),
    ]
    return checks


CHECKS: dict[str, Callable[[], list[Check]]] = {
    "runs and gaps": checks_of_runs_and_gaps,
    "beading": checks_of_beading,
    "bead length": checks_of_the_bead_length,
    "noise alone": checks_of_noise_alone,
    "closed cells": checks_of_closed_cells,
    "free ends": checks_of_free_ends,
    "alignment": checks_of_alignment,
    "comb": checks_of_a_comb,
    "merging lines": checks_of_merging_lines,
    "floor": checks_of_the_floor,
    "strands through crossings": checks_of_strands_through_crossings,
    "polygon net": checks_of_a_polygon_net,
}


@functools.lru_cache(maxsize=None)
def checked(group: str) -> tuple[Check, ...]:
    """The checks of one group, made once for the session. The pictures are sums and
    products of profiles that are too small for a number far from their lines, so the
    arithmetic that builds them leaves an underflow alone."""
    with np.errstate(under="ignore"):
        return tuple(CHECKS[group]())


@pytest.mark.parametrize("group", list(CHECKS))
def test_a_measure_reads_what_was_built_into_a_synthetic_picture(group: str) -> None:
    failed = [str(check) for check in checked(group) if not check.passes]
    assert not failed, "\n".join(failed)


def test_the_checks_on_synthetic_pictures_are_58() -> None:
    counts = {group: len(checked(group)) for group in CHECKS}
    assert sum(counts.values()) == 58, counts
    names = [check.name for group in CHECKS for check in checked(group)]
    assert len(set(names)) == len(names), "two checks have one name"


# ----------------------------------------------------------------------------
# a planted net: walls with brightnesses of their own
# ----------------------------------------------------------------------------
SIDE = 300
FIRST = 14
BAR = 6


def standard_noise(rng: np.random.Generator, shape: tuple[int, ...]) -> np.ndarray:
    """Noise of mean 0 and SD 1 made of uniform numbers alone, the sum of twelve less 6: of
    all that a generator draws, these are the least likely ever to be drawn otherwise."""
    return rng.random((12, *shape)).sum(axis=0) - 6.0


def planted_net(
    seed: int,
    levels: tuple[float, float] = (0.2, 0.8),
    pitch: int = 8,
    gaps: int = 0,
    gap_px: int = 3,
    dim: float = 1.0,
    noise: float = 0.0,
) -> dict[str, Any]:
    """A square net on 300 x 300 pixels of 10 um, in whole grey levels.

    Its lines run along rows and columns ``pitch`` pixels apart, from the first to the
    last of them, with a Gaussian cross-section of 20 um. Every wall, the stretch of a
    line between two junctions, has a level of its own, drawn evenly between the two
    ``levels`` (shares of the white); a junction has the level of its brightest wall.
    The floor lies at 0.08 of the white, and a bar along the upper frame is the white:
    more than one pixel in a hundred, so that the 99th percentile of the picture is the
    bar. ``gaps`` walls lose ``gap_px`` pixels from their middle; ``dim`` darkens walls
    and floor under the same white; ``noise`` is the SD of a noise on every pixel, as a
    share of the white.

    Gives the picture (``img``), the rows and columns of the lines (``centres``), the
    levels of the walls and which of them have a gap, each as an array (2, lines, lines
    - 1): first the walls on the row lines, by line and place along it, then those on
    the column lines.
    """
    rng = np.random.default_rng(seed)
    lines = (SIDE - 2 * FIRST) // pitch + 1
    centres = FIRST + pitch * np.arange(lines)
    low, high = levels
    level_of = low + (high - low) * rng.random((2, lines, lines - 1))
    gapped = np.zeros(level_of.shape, dtype=bool)
    gapped.ravel()[np.argsort(rng.random(gapped.size))[:gaps]] = True
    x = np.arange(SIDE)
    wall = np.clip((x - centres[0]) // pitch, 0, lines - 2)
    on_the_net = (x >= centres[0]) & (x <= centres[-1])
    sigma = FWHM / 2.3548 / UM
    img = np.zeros((SIDE, SIDE))
    for which in (0, 1):
        for k, centre in enumerate(centres):
            along = np.where(on_the_net, level_of[which, k][wall], 0.0)
            along[centres[1:-1]] = np.maximum(level_of[which, k][:-1], level_of[which, k][1:])
            for place in np.flatnonzero(gapped[which, k]):
                start = centres[place] + (pitch - gap_px + 1) // 2
                along[start : start + gap_px] = 0.0
            with np.errstate(under="ignore"):
                across = np.exp(-0.5 * ((x - centre) / sigma) ** 2)
                sheet = across[:, None] * along[None, :]
            img = np.maximum(img, sheet if which == 0 else sheet.T)
    img = dim * np.maximum(img, 0.08)
    img[:BAR] = 1.0
    if noise:
        img = img + noise * standard_noise(rng, img.shape)
    return {
        "img": np.clip(np.round(WHITE * img), 0, 255),
        "centres": centres,
        "pitch": pitch,
        "levels": level_of,
        "gapped": gapped,
    }


def region_of(net: dict[str, Any]) -> np.ndarray:
    """The square of a planted net, three pixels beyond its outer lines."""
    centres = net["centres"]
    region = np.zeros((SIDE, SIDE), dtype=bool)
    region[centres[0] - 3 : centres[-1] + 4, centres[0] - 3 : centres[-1] + 4] = True
    return region


def on_the_walls(net: dict[str, Any], picture: np.ndarray) -> np.ndarray:
    """The value of a picture on the middle of every wall of a planted net, in the layout
    of its levels."""
    centres = net["centres"]
    middles = centres[:-1] + net["pitch"] // 2
    return np.stack([picture[np.ix_(centres, middles)], picture[np.ix_(middles, centres)].T])


def groups_of(first: np.ndarray, second: np.ndarray, nodes: int) -> np.ndarray:
    """The number of the group of every node of a graph, the edges of which join the
    nodes ``first`` and ``second``."""
    edges = (np.ones(len(first), dtype=np.int8), (first, second))
    return connected_components(coo_matrix(edges, shape=(nodes, nodes)), directed=False)[1]


def planted_at(net: dict[str, Any], cut: float) -> dict[str, float]:
    """What the walls of a planted net say at a cut, as a share of the white, without a
    crest and without a labelling of pixels.

    A wall is in the line set when the picture smoothed with half a pixel is at least
    that bright on its middle, and it closes the cells beside it when the picture itself
    is. From the graph of the junctions: the length of the line set per area of the
    region, its free ends (a junction with one wall; a junction without a wall that is
    bright by itself is a lone pixel, with two) per mm, and the share of its largest
    piece. From the graph of the cells, which an open wall joins: the share of the dark
    pixels in groups of cells that do not reach the outside and whose dark pixels have
    the area of a closed cell.
    """
    img, centres, pitch = net["img"], net["centres"], net["pitch"]
    lines = len(centres)
    bright = ndimage.gaussian_filter(img, 0.5)
    kept = on_the_walls(net, bright) >= cut * WHITE
    # junction (i, j) lies on row line i and column line j
    i, j = np.nonzero(kept[0])
    q, p = np.nonzero(kept[1])
    first = np.r_[i * lines + j, p * lines + q]
    second = np.r_[i * lines + j + 1, (p + 1) * lines + q]
    walls_at = np.bincount(np.r_[first, second], minlength=lines * lines)
    alone = (walls_at == 0) & (bright[np.ix_(centres, centres)].ravel() >= cut * WHITE)
    ends = int((walls_at == 1).sum() + 2 * alone.sum())
    piece = groups_of(first, second, lines * lines)
    walls_of_piece = np.bincount(piece[first], minlength=lines * lines)
    lengths = np.r_[pitch * walls_of_piece[walls_of_piece > 0] + 1.0, np.ones(alone.sum())]
    inner = ndimage.binary_erosion(region_of(net), structure=oc.EIGHT, iterations=2)
    length_mm = float(lengths.sum()) * UM * 1e-3
    # cell (i, j) lies below row line i and right of column line j
    cells = lines - 1
    outside = cells * cells
    closes = on_the_walls(net, img) >= cut * WHITE
    i, j = np.nonzero(~closes[0])
    q, p = np.nonzero(~closes[1])
    one_side = np.r_[
        np.where(i > 0, (i - 1) * cells + j, outside),
        np.where(q > 0, p * cells + q - 1, outside),
    ]
    other_side = np.r_[
        np.where(i < cells, i * cells + j, outside),
        np.where(q < cells, p * cells + q, outside),
    ]
    group = groups_of(one_side, other_side, cells * cells + 1)
    rows, cols = np.nonzero(img < cut * WHITE)
    ci, cj = (rows - FIRST) // pitch, (cols - FIRST) // pitch
    in_a_cell = (rows >= FIRST) & (cols >= FIRST) & (ci < cells) & (cj < cells)
    of_pixel = np.where(
        in_a_cell, group[np.clip(ci * cells + cj, 0, outside)], group[outside]
    )
    area_um2 = np.bincount(of_pixel, minlength=cells * cells + 1) * UM * UM
    closed = (area_um2 >= oc.CELL_LEAST_UM2) & (area_um2 <= oc.CELL_MOST_UM2)
    closed[group[outside]] = False
    nothing = float("nan")
    return {
        "line_mm_per_mm2": length_mm / (inner.sum() * UM * UM * 1e-6),
        "ends_per_mm": ends / length_mm if len(lengths) else nothing,
        "largest_piece_share": (
            float(lengths.max() / lengths.sum()) if len(lengths) else nothing
        ),
        "closed_share": float(area_um2[closed].sum() / (len(rows) * UM * UM)),
    }


def along_the_lines(net: dict[str, Any], cut: float) -> dict[str, float]:
    """The runs and gaps along the lines of a planted net at a cut, from the brightness on
    their axes cut in one dimension: the run that holds a random point of the visible
    line, and the median depth of a gap."""
    bright = ndimage.gaussian_filter(net["img"], 0.5)
    centres = net["centres"]
    span = slice(centres[0], centres[-1] + 1)
    runs, depths = [], []
    for series in [*bright[centres, span], *bright[span, centres].T]:
        on = series >= cut * WHITE
        edges = np.flatnonzero(np.diff(np.r_[False, on, False].astype(np.int8)))
        starts, ends = edges[::2], edges[1::2]
        runs += ((ends - starts) * UM).tolist()
        for k in range(len(starts) - 1):
            beside = np.r_[series[starts[k] : ends[k]], series[starts[k + 1] : ends[k + 1]]]
            depths.append(series[ends[k] : starts[k + 1]].mean() / beside.mean())
    lengths = np.array(runs)
    return {
        "run_weighted_um": float((lengths**2).sum() / lengths.sum()),
        "gap_depth": float(np.median(depths)),
    }


@pytest.mark.parametrize("seed", [0, 1, 2])
def test_a_planted_net_returns_its_answer_at_the_cut_for_15_mm_of_line(seed: int) -> None:
    """A net with meshes of 80 um, 25 mm of line per mm2, whose walls are evenly bright
    from 0.2 to 0.8 of the white: the cut that leaves 15 mm/mm2 keeps the brighter three
    fifths of the walls, and the others are the gaps. What the door returns at that cut
    is what the graph of the planted walls says, within the tolerances of the checks:
    the closed share within 0.02 and the free ends per mm within a tenth."""
    net = planted_net(seed)

    found = oc.continuity(net["img"], UM, region_of(net))

    assert found["W"] == WHITE
    assert 0.38 < found["cut"] < 0.41
    planted = planted_at(net, found["cut"])
    # the cut leaves the length that was asked for, of the picture and of the planted walls
    assert found["line_mm_per_mm2"] == pytest.approx(oc.LINE_MM_PER_MM2, rel=0.05)
    assert planted["line_mm_per_mm2"] == pytest.approx(oc.LINE_MM_PER_MM2, rel=0.05)
    assert found["line_mm_per_mm2"] == pytest.approx(planted["line_mm_per_mm2"], rel=0.02)
    assert 0.4 < planted["closed_share"] < 0.7
    assert found["closed_share"] == pytest.approx(planted["closed_share"], abs=0.02)
    assert planted["ends_per_mm"] > 1.5
    assert found["ends_per_mm"] == pytest.approx(planted["ends_per_mm"], rel=0.10)
    assert found["largest_piece_share"] == pytest.approx(
        planted["largest_piece_share"], abs=0.02
    )
    # Along the lines. A strand ends at some crossings of a net where the line goes on,
    # so the run that holds a random point reads short, by 4 to 9 % here.
    on_the_axes = along_the_lines(net, found["cut"])
    assert found["run_weighted_um"] == pytest.approx(on_the_axes["run_weighted_um"], rel=0.12)
    assert found["run_weighted_um"] < on_the_axes["run_weighted_um"]
    assert found["gap_depth"] == pytest.approx(on_the_axes["gap_depth"], abs=0.12)
    assert 0.4 < on_the_axes["gap_depth"] < 0.7


def test_the_answer_of_a_planted_net_is_that_of_its_walls() -> None:
    """The graph of the walls against what can be said without it: with every wall bright
    the net is closed, 25 mm/mm2 long, without an end and in one piece, and the dark
    pixels inside its outer lines are the closed share; under its dimmest wall every
    wall is kept, and above its brightest none."""
    net = planted_net(0, levels=(0.5, 0.5))
    img, centres = net["img"], net["centres"]
    inside = np.zeros(img.shape, dtype=bool)
    inside[centres[0] : centres[-1] + 1, centres[0] : centres[-1] + 1] = True
    dark = img < 0.3 * WHITE

    planted = planted_at(net, 0.3)

    assert planted["closed_share"] == pytest.approx((dark & inside).sum() / dark.sum())
    assert planted["ends_per_mm"] == 0.0 and planted["largest_piece_share"] == 1.0
    assert planted["line_mm_per_mm2"] == pytest.approx(25.0, rel=0.03)
    varied = planted_net(0)
    dark = varied["img"] < 0.1 * WHITE
    under, over = planted_at(varied, 0.1), planted_at(varied, 0.9)
    assert under["ends_per_mm"] == 0.0 and under["largest_piece_share"] == 1.0
    assert under["closed_share"] == pytest.approx((dark & inside).sum() / dark.sum())
    assert over["line_mm_per_mm2"] == 0.0 and over["closed_share"] == 0.0
    assert np.isnan(over["ends_per_mm"]) and np.isnan(over["largest_piece_share"])
    # the brightness that the line set reads on a wall is its level, less the tenth
    # that the smoothing with half a pixel takes of a line of 20 um
    on_walls = on_the_walls(varied, ndimage.gaussian_filter(varied["img"], 0.5)) / WHITE
    assert np.abs(on_walls / varied["levels"] - 0.893).max() < 0.02


# ----------------------------------------------------------------------------
# a synthetic scan
# ----------------------------------------------------------------------------
def band(
    shape: tuple[int, int],
    a: Sequence[float],
    b: Sequence[float],
    width_um: float,
    edge_sd_um: float,
    um: float,
) -> np.ndarray:
    """A wide vessel: 1 inside, error-function edges (0 to 1)."""
    d = distance_to_segment(shape, a, b) * um
    s = np.sqrt(2.0) * edge_sd_um
    return 0.5 * (erf((d + width_um / 2) / s) - erf((d - width_um / 2) / s))


@functools.lru_cache(maxsize=None)
def synthetic_scan(dim: float = 1.0, capillaries: int = 520) -> dict[str, Any]:
    """A picture like a superficial scan of 3 mm, in whole grey levels: two wide vessels
    of 80 and 55 um, a zone of 260 um without capillaries, and straight capillaries of
    random place, direction and length, each with a brightness of its own between 0.25
    and 0.75 of the plateau of the wide vessels, on a background of 30, with a grain of
    15 % on the signal and a noise of 4 grey levels. ``dim`` darkens the capillaries
    alone. Everything random is made of uniform numbers.

    Gives the picture (``img``), the zone as row, column and radius in pixels (``hole``)
    and the wide vessels as a map from 0 to 1 (``wide``).
    """
    rng = np.random.default_rng(2026)
    size = 304
    shape = (size, size)
    hole = (size * 0.52, size * 0.47, 260.0 / SCAN_UM)
    wide = np.maximum(
        band(shape, (-20, 30), (size + 20, 120), 80.0, 6.0, SCAN_UM),
        band(shape, (40, size + 20), (size - 20, size * 0.62), 55.0, 6.0, SCAN_UM),
    )
    lines = np.zeros(shape)
    centre = np.array(hole[:2])
    drawn = 0
    with np.errstate(under="ignore"):  # far from a line its profile is 0
        while drawn < capillaries:
            a = size * rng.random(2)
            angle = np.pi * rng.random()
            length = 30.0 + 60.0 * rng.random()
            peak = 0.25 + 0.5 * rng.random()
            b = a + length * np.array([np.sin(angle), np.cos(angle)])
            nearest = np.clip(np.dot(centre - a, b - a) / np.dot(b - a, b - a), 0, 1)
            if np.hypot(*(a + nearest * (b - a) - centre)) < hole[2]:
                continue
            drawn += 1
            lines = np.maximum(lines, peak * line(shape, a, b, 22.0, SCAN_UM))
        clean = 30.0 + 170.0 * np.maximum(wide, dim * lines)
        img = 30.0 + (clean - 30.0) * (1.0 + 0.15 * standard_noise(rng, shape))
    img += 4.0 * standard_noise(rng, shape)
    return {"img": np.round(np.clip(img, 0, 255)), "hole": hole, "wide": wide}


@functools.lru_cache(maxsize=None)
def parafovea_of_the_scan() -> np.ndarray:
    """The region in which the bed of the synthetic scan is measured."""
    return oc.parafovea(synthetic_scan()["img"], SCAN_UM)


@functools.lru_cache(maxsize=None)
def read_scan(line_mm_per_mm2: float = oc.LINE_MM_PER_MM2) -> dict[str, float]:
    """The synthetic scan through the door, in its parafovea."""
    return oc.continuity(
        synthetic_scan()["img"], SCAN_UM, parafovea_of_the_scan(), line_mm_per_mm2
    )


# ----------------------------------------------------------------------------
# what reading at equal length is for
# ----------------------------------------------------------------------------
def test_the_line_set_at_the_cut_has_the_length_that_was_asked_for() -> None:
    read = {length: read_scan(length) for length in (10.0, 15.0, 20.0)}

    for length, found in read.items():
        assert found["line_mm_per_mm2"] == pytest.approx(length, rel=0.05), length
    assert read[10.0]["cut"] > read[15.0]["cut"] > read[20.0]["cut"] > 0.15
    assert read_scan() == read[15.0] and oc.LINE_MM_PER_MM2 == 15.0
    # with less line the bed is more broken and more open
    assert read[10.0]["ends_per_mm"] > read[15.0]["ends_per_mm"] > read[20.0]["ends_per_mm"]
    assert (
        read[10.0]["closed_share"] < read[15.0]["closed_share"] < read[20.0]["closed_share"]
    )
    # W, the floor and the beading are read without a cut
    for key in ("W", "floor_level", "strand_beading_cv"):
        assert read[10.0][key] == read[15.0][key] == read[20.0][key], key


def test_a_dimmer_bed_is_more_open_at_a_fixed_cut_and_not_at_equal_length() -> None:
    """Capillaries that are a fifth dimmer under the same white: at a fixed cut of 0.4 W
    the closed share falls to a fraction, because fewer lines are left; at the cut that
    leaves 15 mm of line per mm2 the same lines are left, and the bed reads as it did."""
    net, dimmer = planted_net(0), planted_net(0, dim=0.8)
    region = region_of(net)

    as_it_is = oc.continuity(net["img"], UM, region)
    dimmed = oc.continuity(dimmer["img"], UM, region)

    at_a_fixed_cut = [
        oc.closed_cells(each["img"] >= 0.4 * WHITE, UM)["share"] for each in (net, dimmer)
    ]
    assert at_a_fixed_cut[0] > 0.45 and at_a_fixed_cut[1] < 0.15
    assert as_it_is["W"] == dimmed["W"] == WHITE
    assert dimmed["cut"] == pytest.approx(0.8 * as_it_is["cut"], rel=0.02)
    assert dimmed["closed_share"] == pytest.approx(as_it_is["closed_share"], abs=0.03)
    assert dimmed["ends_per_mm"] == pytest.approx(as_it_is["ends_per_mm"], rel=0.10)
    assert dimmed["largest_piece_share"] == pytest.approx(
        as_it_is["largest_piece_share"], abs=0.02
    )
    # and on a scan with grain and noise, whose capillaries alone are dimmed
    scan, dim_scan = synthetic_scan()["img"], synthetic_scan(dim=0.8)["img"]
    region = parafovea_of_the_scan()
    dimmed = oc.continuity(dim_scan, SCAN_UM, region)
    at_a_fixed_cut = [
        oc.closed_cells(each >= 0.4 * oc.white(each), SCAN_UM)["share"]
        for each in (scan, dim_scan)
    ]
    assert at_a_fixed_cut[1] < 0.65 * at_a_fixed_cut[0]
    assert dimmed["cut"] < 0.9 * read_scan()["cut"]
    assert dimmed["closed_share"] == pytest.approx(read_scan()["closed_share"], rel=0.10)
    assert dimmed["ends_per_mm"] == pytest.approx(read_scan()["ends_per_mm"], rel=0.10)


def test_what_is_read_at_equal_length_does_not_move_with_the_display() -> None:
    """A picture shown at 0.8 of its brightness, in whole grey levels: the cut as a share
    of the white, the free ends and the beading stay."""
    scan = synthetic_scan()["img"]

    shown_darker = oc.continuity(np.round(0.8 * scan), SCAN_UM, parafovea_of_the_scan())

    as_it_is = read_scan()
    assert shown_darker["W"] == pytest.approx(0.8 * as_it_is["W"], abs=0.5)
    assert shown_darker["cut"] == pytest.approx(as_it_is["cut"], rel=0.03)
    assert shown_darker["line_mm_per_mm2"] == pytest.approx(15.0, rel=0.05)
    assert shown_darker["ends_per_mm"] == pytest.approx(as_it_is["ends_per_mm"], rel=0.12)
    assert shown_darker["strand_beading_cv"] == pytest.approx(
        as_it_is["strand_beading_cv"], rel=0.05
    )
    assert shown_darker["floor_level"] == pytest.approx(as_it_is["floor_level"], rel=0.03)


# ----------------------------------------------------------------------------
# the door
# ----------------------------------------------------------------------------
def test_the_door_gives_the_numbers_of_the_dictionary() -> None:
    found = read_scan()

    assert list(found) == list(oc.QUANTITIES)
    assert all(type(value) is float and np.isfinite(value) for value in found.values())
    assert json.loads(json.dumps(found)) == found
    for name, quantity in oc.QUANTITIES.items():
        assert isinstance(quantity, om.Quantity), name
        assert quantity.meaning and quantity.meaning == quantity.meaning.strip(), name
        assert quantity.unit == quantity.unit.strip(), name
    # the nine numbers that are read at equal length of line, and the length that the
    # line set has at the cut that was found
    assert set(oc.QUANTITIES) == {
        "W",
        "cut",
        "line_mm_per_mm2",
        "closed_share",
        "ends_per_mm",
        "run_weighted_um",
        "gap_depth",
        "largest_piece_share",
        "floor_level",
        "strand_beading_cv",
    }
    at_the_cut = [name for name, q in oc.QUANTITIES.items() if q.meaning.startswith("at the")]
    assert at_the_cut == list(oc.QUANTITIES)[2:8]
    assert oc.QUANTITIES["cut"].unit == oc.QUANTITIES["floor_level"].unit == "W"


def test_the_lines_of_code_in_the_text_of_the_module_run() -> None:
    """The example at the head of the module is run as it is written, on the synthetic
    scan: a text that the code does not bear fails here."""
    after = (oc.__doc__ or "").split("::\n", 1)[1]
    written = []
    for line in after.splitlines():
        if line and not line.startswith("    "):
            break
        written.append(line[4:])
    example = "\n".join(written).strip()
    assert example.count("\n") == 6 and "oc.continuity(" in example
    names: dict[str, Any] = {"superficial": synthetic_scan()["img"]}

    exec(compile(example, "the text of the module", "exec"), names)

    scan = synthetic_scan()["img"]
    region = oc.parafovea(scan, 9.87, om.valid_mask("angiovue_3mm", scan.shape))
    assert np.array_equal(names["region"], region) and region.sum() > 40000
    assert names["bed"] == oc.continuity(scan, 9.87, region)
    assert list(names["bed"]) == list(oc.QUANTITIES)
    assert 0.0 < names["bed"]["closed_share"] < 1.0


def test_the_door_is_made_of_the_measures_behind_it() -> None:
    """What the door returns is what the functions of the module give for the picture,
    one after the other: its numbers are theirs."""
    img, region = synthetic_scan()["img"], parafovea_of_the_scan()
    w = oc.white(img)
    crest = oc.crests(img, SCAN_UM, region, w)
    strands = oc.strands(crest["crest"], crest["brightness"])
    units = oc.strand_image(strands, img.shape)
    cut, lengths = oc.cut_for_length(crest, w, region, SCAN_UM, units)
    lines = oc.line_set(crest, cut * w, region, SCAN_UM, units=units)
    runs = oc.summarise_runs(
        oc.runs_and_gaps(strands, crest["brightness"], cut * w, SCAN_UM),
        lines["area_mm2"],
        SCAN_UM,
    )

    found = read_scan()

    assert w == np.percentile(img, 99.0) == found["W"]
    assert found == {
        "W": w,
        "cut": cut,
        "line_mm_per_mm2": lines["length_mm_per_mm2"],
        "closed_share": oc.closed_cells(img >= cut * w, SCAN_UM)["share"],
        "ends_per_mm": lines["ends_per_mm"],
        "run_weighted_um": runs["run_weighted_um"],
        "gap_depth": runs["gap_depth_median"],
        "largest_piece_share": lines["largest_piece_share"],
        "floor_level": oc.floor_measures(img, region, w, SCAN_UM)["floor_level"],
        "strand_beading_cv": oc.beading(strands, crest["brightness"], w)["bead_cv"],
    }
    # the cut lies between the two of the cuts of the search about the length asked for
    assert tuple(lengths) == oc.LENGTH_CUTS
    below = max(c for c, length in lengths.items() if length >= oc.LINE_MM_PER_MM2)
    assert below < cut < below + 0.05
    assert all(np.diff(list(lengths.values())) <= 0)


def test_the_white_and_the_closed_share_are_of_the_whole_picture() -> None:
    """The region is where the bed is measured. W and the closed share do not read it;
    the lines, the floor and the beading read nothing else."""
    img, region = synthetic_scan()["img"], parafovea_of_the_scan()
    found = read_scan()
    assert found["W"] == oc.white(img) and found["W"] != oc.white(img, region)
    assert (
        found["closed_share"]
        == oc.closed_cells(img >= found["cut"] * found["W"], SCAN_UM)["share"]
    )
    # outside the region and the reach of its filters the picture may hold anything that
    # is not brighter than its white
    far = ndimage.distance_transform_edt(~region) > 30
    assert far.sum() > 5000
    other = img.copy()
    other[far] = np.where(other[far] < found["W"], 20.0, other[far])
    elsewhere = oc.continuity(other, SCAN_UM, region)
    assert elsewhere["W"] == found["W"]
    for key in ("cut", "line_mm_per_mm2", "ends_per_mm", "run_weighted_um", "gap_depth"):
        assert elsewhere[key] == found[key], key
    for key in ("largest_piece_share", "floor_level", "strand_beading_cv"):
        assert elsewhere[key] == found[key], key
    assert elsewhere["closed_share"] != found["closed_share"]
    # with a brighter white every share of it is another: the line set is cut elsewhere
    whiter = img.copy()
    whiter[far] = 255.0
    assert oc.continuity(whiter, SCAN_UM, region)["W"] == 255.0
    assert oc.continuity(whiter, SCAN_UM, region)["cut"] < found["cut"]
    # a mask of 0 and 1 is a mask, and no mask is every pixel
    assert oc.continuity(img, SCAN_UM, region.astype(np.uint8)) == found
    everywhere = oc.continuity(img, SCAN_UM)
    assert everywhere == oc.continuity(img, SCAN_UM, np.ones(img.shape, dtype=bool))
    assert everywhere["cut"] != found["cut"]


def test_a_pixel_at_the_cut_is_bright() -> None:
    """The dark ground is what lies below the cut. A net whose walls are three pixels
    wide, the middle one above the cut and the two beside it at the cut to the grey
    level, closes cells of 5 x 5 pixels: with the pixels at the cut for ground, the
    cells would be the 7 x 7 pixels between the middle lines."""
    side, lines = 120, 12
    centres = 14 + 8 * np.arange(lines)
    span = slice(centres[0], centres[-1] + 1)
    axes = np.zeros((side, side), dtype=bool)
    axes[centres, span] = True
    axes[span, centres] = True
    walls = ndimage.binary_dilation(axes, structure=oc.EIGHT)
    img = np.where(axes, 160.0, np.where(walls, 150.0, 0.0))
    img[:3] = 200.0  # the white: more than one pixel in a hundred
    region = np.zeros((side, side), dtype=bool)
    region[centres[0] - 3 : centres[-1] + 4, centres[0] - 3 : centres[-1] + 4] = True

    found = oc.continuity(img, UM, region)

    # the net is longer than 15 mm/mm2 at every cut, so the cut is the last of the search
    assert found["W"] == 200.0 and found["cut"] == 0.75 and found["cut"] * found["W"] == 150.0
    assert found["line_mm_per_mm2"] == pytest.approx(25.0, rel=0.03)
    cells = (lines - 1) ** 2
    assert found["closed_share"] == pytest.approx(cells * 25 / (img < 150.0).sum())
    assert cells * 49 / (img <= 150.0).sum() > 1.4 * found["closed_share"]


def same_numbers(one: dict[str, float], other: dict[str, float]) -> bool:
    """Whether two results hold the same numbers, a NaN being the same as a NaN."""
    return list(one) == list(other) and all(
        one[key] == other[key] or (np.isnan(one[key]) and np.isnan(other[key])) for key in one
    )


def test_what_a_picture_does_not_have_is_nan() -> None:
    img, region = synthetic_scan()["img"], parafovea_of_the_scan()
    read_without_a_cut = ("W", "floor_level", "strand_beading_cv")

    # no cut leaves 60 mm of line per mm2
    too_much = oc.continuity(img, SCAN_UM, region, 60.0)
    assert all(np.isnan(too_much[key]) for key in too_much if key not in read_without_a_cut)
    assert all(too_much[key] == read_scan()[key] for key in read_without_a_cut)
    # a region without a pixel: the white of the picture, and nothing else
    nowhere = oc.continuity(img, SCAN_UM, np.zeros(img.shape, dtype=bool))
    assert nowhere["W"] == read_scan()["W"]
    assert all(np.isnan(value) for key, value in nowhere.items() if key != "W")
    # a picture without anything in it has no line, and a black one no white to speak of
    flat = oc.continuity(np.full((120, 120), 7.0), 10.0)
    assert flat["W"] == 7.0 and flat["floor_level"] == pytest.approx(1.0)
    assert all(np.isnan(flat[key]) for key in flat if key not in ("W", "floor_level"))
    black = oc.continuity(np.zeros((120, 120)), 10.0)
    assert black["W"] == 0.0
    assert all(np.isnan(value) for key, value in black.items() if key != "W")
    # lines that are too short and too dim for the beading
    rng = np.random.default_rng(1)
    specks = np.zeros((120, 120))
    specks[rng.integers(5, 115, 60), rng.integers(5, 115, 60)] = 200.0
    assert np.isnan(oc.continuity(specks, 10.0)["strand_beading_cv"])
    # where the picture still has more line than was asked for at the highest cut of the
    # search, the cut is that cut, and the length says that it is not the length asked for
    net = planted_net(0, levels=(0.9, 0.9))
    bright = oc.continuity(net["img"], UM, region_of(net), 5.0)
    assert bright["cut"] == oc.LENGTH_CUTS[-1] == 0.75
    assert bright["line_mm_per_mm2"] == pytest.approx(25.0, rel=0.03)


REFUSED_AT_THE_DOORS: dict[str, tuple[Callable[[], Any], str]] = {
    "no picture": (
        lambda: oc.continuity(None, 10.0),
        r"A picture \(picture\) is a 2-D array of grey levels.*got a value of the type "
        "NoneType",
    ),
    "text for a picture": (
        lambda: oc.continuity("scan.png", 10.0),
        r"A picture \(picture\) is a 2-D array of grey levels.*type str",
    ),
    "a picture in colours": (
        lambda: oc.continuity(np.zeros((32, 32, 3)), 10.0),
        r"A picture \(picture\) is a 2-D array.*shape \(32, 32, 3\)",
    ),
    "a picture without pixels": (
        lambda: oc.continuity(np.zeros((0, 32)), 10.0),
        r"A picture \(picture\) is a 2-D array.*shape \(0, 32\)",
    ),
    "a pixel that is no number": (
        lambda: oc.continuity(np.where(np.eye(40) > 0, np.nan, 5.0), 10.0),
        r"A picture \(picture\) holds grey levels, which are finite numbers; 40 of its "
        "pixels are NaN or infinite",
    ),
    "a pixel without an end": (
        lambda: oc.continuity(np.where(np.eye(40) > 0, np.inf, 5.0), 10.0),
        r"A picture \(picture\) holds grey levels, which are finite numbers",
    ),
    "pixels of no size": (
        lambda: oc.continuity(np.zeros((32, 32)), 0.0),
        r"size of a pixel \(pixel_um\) is a number of micrometres above 0; got 0.0",
    ),
    "pixels of a size below 0": (
        lambda: oc.continuity(np.zeros((32, 32)), -10.0),
        r"size of a pixel \(pixel_um\).*got -10.0",
    ),
    "a size of a pixel as text": (
        lambda: oc.continuity(np.zeros((32, 32)), "9.87"),
        r"size of a pixel \(pixel_um\).*got '9.87'",
    ),
    "a size of a pixel that is no number": (
        lambda: oc.continuity(np.zeros((32, 32)), float("nan")),
        r"size of a pixel \(pixel_um\).*got nan",
    ),
    "a truth value for the size of a pixel": (
        lambda: oc.continuity(np.zeros((32, 32)), True),
        r"size of a pixel \(pixel_um\).*got True",
    ),
    "a mask of another shape": (
        lambda: oc.continuity(np.zeros((32, 32)), 10.0, np.ones((32, 31), dtype=bool)),
        r"mask of a picture \(valid\) has the shape of the picture, \(32, 32\); got "
        r"\(32, 31\)",
    ),
    "no length of line": (
        lambda: oc.continuity(np.zeros((32, 32)), 10.0, None, 0.0),
        r"length of line at which a picture is read \(line_mm_per_mm2\) is a number of mm "
        "per mm2 above 0; got 0.0",
    ),
    "a length of line below 0": (
        lambda: oc.continuity(np.zeros((32, 32)), 10.0, line_mm_per_mm2=-15.0),
        r"\(line_mm_per_mm2\).*got -15.0",
    ),
    "a length of line without an end": (
        lambda: oc.continuity(np.zeros((32, 32)), 10.0, line_mm_per_mm2=float("inf")),
        r"\(line_mm_per_mm2\).*got inf",
    ),
    "a length of line as text": (
        lambda: oc.continuity(np.zeros((32, 32)), 10.0, line_mm_per_mm2="15"),
        r"\(line_mm_per_mm2\).*got '15'",
    ),
    "pixels that the crest filter does not span": (
        lambda: oc.continuity(np.zeros((32, 32)), 80.5),
        r"size of a pixel \(pixel_um\) is above 0 and at most 80 um.*got 80.5",
    ),
    "a picture smaller than the crest filter": (
        lambda: oc.continuity(np.zeros((16, 300)), 10.0),
        r"Gaussian of 20 um, which at 10.0 um a pixel \(pixel_um\) is 17 pixels long: "
        r"longer than the shorter side of the picture, 16 pixels.*more than 10.67 um",
    ),
    "pixels so small that the crest filter has no end": (
        lambda: oc.continuity(np.zeros((300, 300)), 1e-9),
        r"\(pixel_um\) is 160000000001 pixels long.*300 pixels.*more than 0.5351 um",
    ),
    "a picture of one pixel": (
        lambda: oc.continuity(np.zeros((1, 1)), 10.0),
        r"shorter side of the picture, 1 pixels. No size of a pixel serves a picture that "
        "small",
    ),
    "a region of no picture": (
        lambda: oc.parafovea(None, 10.0),
        r"A picture \(superficial\) is a 2-D array of grey levels.*NoneType",
    ),
    "a region on pixels of no size": (
        lambda: oc.parafovea(np.zeros((32, 32)), 0.0),
        r"size of a pixel \(pixel_um\).*got 0.0",
    ),
    "a region under a mask of another shape": (
        lambda: oc.parafovea(np.zeros((32, 32)), 10.0, np.ones((4, 4))),
        r"mask of a picture \(valid\).*got \(4, 4\)",
    ),
    "a region of a picture with a pixel that is no number": (
        lambda: oc.parafovea(np.full((32, 32), np.nan), 10.0),
        r"A picture \(superficial\) holds grey levels.*1024 of its pixels",
    ),
    "a tracing of no picture": (
        lambda: oc.trace([1.0, 2.0, 3.0], 10.0),
        r"A picture \(picture\) is a 2-D array of grey levels.*type list",
    ),
    "a tracing on pixels of no size": (
        lambda: oc.trace(np.zeros((32, 32)), -1.0),
        r"size of a pixel \(pixel_um\).*got -1.0",
    ),
    "a tracing under a mask of another shape": (
        lambda: oc.trace(np.zeros((32, 32)), 10.0, np.ones((32,))),
        r"mask of a picture \(valid\).*got \(32,\)",
    ),
    "a tracing on pixels that the crest filter does not span": (
        lambda: oc.trace(np.zeros((32, 32)), 400.0),
        r"size of a pixel \(pixel_um\) is above 0 and at most 80 um.*got 400.0",
    ),
    "a tracing of a picture smaller than the crest filter": (
        lambda: oc.trace(np.zeros((300, 12)), 10.0),
        r"\(pixel_um\) is 17 pixels long.*12 pixels",
    ),
    "crests on pixels so small that their filter has no end": (
        lambda: oc.crests(np.zeros((120, 120)), 1e-9),
        r"which at 1e-09 um a pixel \(um\) is 160000000001 pixels long",
    ),
    "crests on pixels that their filter does not span": (
        lambda: oc.crests(np.zeros((120, 120)), 81.0),
        r"size of a pixel \(um\) is above 0 and at most 80 um.*got 81.0",
    ),
    "a tracing at a cut below 0": (
        lambda: oc.trace(np.zeros((32, 32)), 10.0, cut=-1.0),
        r"cut of the tracer \(cut\) is a share of the white.*got -1.0",
    ),
    "a tracing at a cut that is no number": (
        lambda: oc.trace(np.zeros((32, 32)), 10.0, cut=float("nan")),
        r"cut of the tracer \(cut\).*got nan",
    ),
    "a tracing without the pieces below a length that is no length": (
        lambda: oc.trace(np.zeros((32, 32)), 10.0, least_um=-5.0),
        r"least length of a piece of the tracer \(least_um\).*got -5.0",
    ),
    "a drawing on pixels of no size": (
        lambda: oc.tracing_measures(a_drawing(), 0),
        r"size of a pixel \(um\) is a number of micrometres above 0; got 0",
    ),
    "a drawing on pixels of a size below 0": (
        lambda: oc.tracing_measures(a_drawing(), -10.0),
        r"size of a pixel \(um\).*got -10.0",
    ),
    "a drawing on pixels of a size that is no number": (
        lambda: oc.tracing_measures(a_drawing(), float("nan")),
        r"size of a pixel \(um\).*got nan",
    ),
    "a row in the place of a drawing": (
        lambda: oc.tracing_measures(a_drawing()[10], 10.0),
        r"A drawing \(lines\) is a 2-D array of truth values.*shape \(60,\)",
    ),
    "a text in the place of a drawing": (
        lambda: oc.tracing_measures("lines", 10.0),
        r"A drawing \(lines\) is a 2-D array of truth values.*type str",
    ),
    "a table of texts in the place of a drawing": (
        lambda: oc.tracing_measures(np.full((40, 60), "x"), 10.0),
        r"A drawing \(lines\) holds truth values, or 0 and 1; got an array of the type <U1",
    ),
    "a grey picture in the place of a drawing": (
        lambda: oc.tracing_measures(np.where(a_drawing(), 200, 13).astype(np.uint8), 10.0),
        r"A drawing \(lines\) holds truth values, or 0 and 1; 2400 of its pixels hold "
        r"another value \(an array of the type uint8\)\. The lines of a grey picture",
    ),
    "a drawing with a pixel that is no number": (
        lambda: oc.tracing_measures(np.where(a_drawing(), 1.0, np.nan), 10.0),
        r"A drawing \(lines\) holds truth values, or 0 and 1; 2350 of its pixels",
    ),
    "a drawing with a region of another shape": (
        lambda: oc.tracing_measures(a_drawing(), 10.0, np.ones((40, 61), dtype=bool)),
        r"region of a drawing \(region\) has the shape of the drawing, \(40, 60\); got "
        r"\(40, 61\)",
    ),
    "a drawing with a margin of half a pixel": (
        lambda: oc.tracing_measures(a_drawing(), 10.0, None, 1.5),
        r"margin inside the region \(margin_px\) is a whole number.*got 1.5",
    ),
    "a drawing with a margin below 0": (
        lambda: oc.tracing_measures(a_drawing(), 10.0, None, -1),
        r"margin inside the region \(margin_px\).*got -1",
    ),
    "two drawings of two shapes": (
        lambda: oc.agreement(a_drawing(), a_drawing()[:20], 2.0),
        r"compared \(a, b\) lie on one grid; got the shapes \(40, 60\) and \(20, 60\)",
    ),
    "a grey picture compared with a drawing": (
        lambda: oc.agreement(a_drawing(), 7 * a_drawing().astype(int), 2.0),
        r"A drawing \(b\) holds truth values, or 0 and 1; 50 of its pixels",
    ),
    "no drawing compared with a drawing": (
        lambda: oc.agreement(None, a_drawing(), 2.0),
        r"A drawing \(a\) is a 2-D array of truth values.*type NoneType",
    ),
    "two drawings compared within a tolerance below 0": (
        lambda: oc.agreement(a_drawing(), a_drawing(), -1.0),
        r"tolerance of an agreement \(tolerance_px\).*got -1.0",
    ),
    "two drawings compared within a tolerance that is no number": (
        lambda: oc.agreement(a_drawing(), a_drawing(), float("nan")),
        r"tolerance of an agreement \(tolerance_px\).*got nan",
    ),
}


@pytest.mark.parametrize("case", list(REFUSED_AT_THE_DOORS))
def test_what_the_doors_cannot_read_is_refused_by_the_name_of_the_argument(case: str) -> None:
    """A picture, the size of its pixels, its region and the length of line are checked
    where they come in, and what cannot be read is a ``ValueError`` that says which
    argument it is: not an error from inside numpy or scipy, and not a number of
    something that cannot be."""
    call, said = REFUSED_AT_THE_DOORS[case]

    with pytest.raises(ValueError, match=said):
        call()


def test_a_size_of_a_pixel_that_would_take_memory_without_bound_takes_none() -> None:
    """The crests of a picture are found with a Gaussian of 20 um that reaches 80 um to
    either side: 160 um, in pixels, and one more. With ever smaller pixels that filter
    would grow without bound. It is refused where it would be longer than the shorter
    side of the picture, before an array is made, by the doors and by the step itself;
    the longest that is taken is as long as the side."""
    import tracemalloc

    picture = np.zeros((120, 300))
    refused: list[Callable[[], Any]] = [
        lambda: oc.continuity(picture, 1e-9),
        lambda: oc.trace(picture, 1e-9),
        lambda: oc.crests(picture, 1e-9),
    ]

    tracemalloc.start()
    try:
        for call in refused:
            with pytest.raises(ValueError, match="longer than the shorter side"):
                call()
        peak = tracemalloc.get_traced_memory()[1]
    finally:
        tracemalloc.stop()

    assert peak < 1e6, f"{peak / 1e6:.1f} MB were taken before the refusal"
    # the limit for a side of 120 pixels: a filter of 2 x 59 + 1 pixels
    assert 2 * int(80.0 / 1.345 + 0.5) + 1 == 119 and 2 * int(80.0 / 1.344 + 0.5) + 1 == 121
    oc.crests(picture, 1.345)
    with pytest.raises(ValueError, match=r"is 121 pixels long.*more than 1.345 um"):
        oc.crests(picture, 1.344)
    # and the other end: at 80 um the narrower Gaussian still reaches a neighbour
    assert int(4.0 * oc.CREST_SIGMA_UM / 80.0 + 0.5) == 1
    oc.crests(picture, 80.0)
    # the search for the next line across ends where the picture ends, whatever the size
    # of a pixel
    net = planted_net(0, levels=(0.5, 0.5))
    crest = oc.crests(net["img"], UM, region_of(net))
    lines = oc.line_set(crest, 0.3 * WHITE, region_of(net), UM)
    assert oc.spacing(crest, lines, UM)["spacing_median_um"] == pytest.approx(80.0, abs=5.0)
    assert oc.spacing(crest, lines, 1e-9)["spacing_none_within_reach"] < 0.2


def test_a_picture_gives_the_same_numbers_whatever_kind_of_array_holds_it() -> None:
    img, region = synthetic_scan()["img"], parafovea_of_the_scan()
    before = img.copy()

    for kind in (np.uint8, np.float32, np.int64):
        assert oc.continuity(img.astype(kind), SCAN_UM, region) == read_scan(), kind
        assert np.array_equal(oc.parafovea(img.astype(kind), SCAN_UM), region), kind
    as_rows = oc.continuity(img.tolist(), np.float64(SCAN_UM), region.tolist(), 15)
    assert as_rows == read_scan()
    # the arrays that were handed over are as they were
    assert np.array_equal(img, before) and np.array_equal(region, parafovea_of_the_scan())
    assert img.dtype == np.float64 and region.dtype == bool


def public_callables() -> dict[str, Callable[..., Any]]:
    """Every function of the module that others may call."""
    return {
        name: thing
        for name, thing in vars(oc).items()
        if not name.startswith("_")
        and inspect.isfunction(thing)
        and thing.__module__ == oc.__name__
    }


def test_the_measures_do_not_depend_on_how_numpy_reports_errors() -> None:
    """Vivarium makes numpy raise where it would otherwise warn and carry on with a NaN.
    The measures mean the NaN: a black picture has no floor over its white."""
    black = np.zeros((120, 120))
    with pytest.raises(FloatingPointError):
        oc.floor_measures.__wrapped__(black, None, 0.0, 10.0)

    def measured() -> list[dict[str, float]]:
        img, region = synthetic_scan()["img"], parafovea_of_the_scan()
        results = [oc.continuity(img, SCAN_UM, region), oc.continuity(img, SCAN_UM)]
        for nothing in (black, np.full((120, 120), 7.0), np.full((96, 96), 255.0)):
            results.append(oc.continuity(nothing, 10.0))
            results.append(oc.floor_measures(nothing, None, oc.white(nothing), 10.0))
            results.append(oc.tracing_measures(oc.trace(nothing, 10.0), 10.0))
        return results

    strict = measured()
    with np.errstate(all="warn"):
        ordinary = measured()
    assert len(strict) == len(ordinary) == 11
    for one, other in zip(strict, ordinary, strict=True):
        assert same_numbers(one, other)
    assert np.isnan(strict[3]["floor_grain"]) and strict[0] == read_scan()

    # every function that computes sets the error state for itself
    left_alone = {
        name
        for name, function in public_callables().items()
        if not hasattr(function, "__wrapped__")
    }
    assert left_alone == set()


# ----------------------------------------------------------------------------
# the measures are the ones that real pictures were read with
# ----------------------------------------------------------------------------
# What the measures gave for the synthetic scan when real pictures were read with them:
# the door in the parafovea of the scan, and of the functions behind it the tracer's
# drawing, the curve of the closed share of the whole picture, the floor, and the line set
# at 0.3 W with what lies ahead of its ends, its alignment and its spacing. A change of a
# definition, or of a library under one, moves these numbers, and with them every
# comparison of a rendered picture with a real one: the real pictures then have to be
# measured again.
REFERENCE_NUMBERS: dict[str, float] = {
    "W": 212.0,
    "cut": 0.44446567259209,
    "line_mm_per_mm2": 15.03829586737692,
    "closed_share": 0.39736661252030486,
    "ends_per_mm": 11.513413233357445,
    "run_weighted_um": 318.61975610334537,
    "gap_depth": 0.8069593745132156,
    "largest_piece_share": 0.5477082234854924,
    "floor_level": 0.237936698700845,
    "strand_beading_cv": 0.09734168779454472,
    "region_pixels": 49162.0,
    "crest_pixels": 9127.0,
    "line_set_0p3_length_mm_per_mm2": 20.697168665664908,
    "line_set_0p3_ends_per_mm": 2.3499852108291592,
    "line_set_0p3_share_in_links": 0.8415586910723819,
    "line_set_0p3_piece_weighted_um": 47427.25709517644,
    "tracer_length_mm_per_mm2": 21.02799665388163,
    "tracer_ends_per_mm": 2.1802089030445946,
    "tracer_cells_per_mm2": 38.22222222222222,
    "tracer_cell_area_median_um2": 2824.1862880886424,
    "closed_at_0p4": 0.5450143191877115,
    "closed_close1_at_0p4": 0.6053274732496765,
    "enlarged_closed": 0.5295406949916587,
    "cut_of_half_closed": 0.4135485757440228,
    "closed_mean_over_cuts": 0.44547394551185293,
    "closed_at_a_bright_share_of_0p3": 0.36910120961567905,
    "floor_grain": 0.020980188679245282,
    "floor_level_p90": 0.39710860881562543,
    "specks_per_mm2_0.4": 36.761039465892814,
    "ahead_within_60um": 0.8229665071770335,
    "side_within_60um": 0.5765550239234449,
    "alignment_between": -0.24305239408846308,
    "spacing_median_um": 56.332631254847584,
}
# The synthetic scan itself, as SHA-256 of its grey levels: the numbers are held for this
# picture and for no other. It is carried from machine to machine, by the rule of the
# digest of the reference scan of the measures: the picture is made with floating-point
# arithmetic and rounded to whole grey levels, so a numerical library that rounds a last
# digit otherwise can move a pixel by one level. Where the digest moves and neither the
# generator nor the way the picture is built has changed, the pictures of the two
# machines are compared first.
REFERENCE_SCAN_SHA256 = "9b2f3ce29262a48846a31eab8a43748ecbcc3dd83335031386c02f001bb888bb"


@functools.lru_cache(maxsize=None)
def measured_reference() -> dict[str, float]:
    """The numbers of the synthetic scan that are held, measured once for the session."""
    img, region = synthetic_scan()["img"], parafovea_of_the_scan()
    w = oc.white(img)
    crest = oc.crests(img, SCAN_UM, region, w)
    units = oc.strand_image(oc.strands(crest["crest"], crest["brightness"]), img.shape)
    lines = oc.line_set(crest, 0.3 * w, region, SCAN_UM, units=units)
    traced = oc.tracing_measures(oc.trace(img, SCAN_UM, region), SCAN_UM, region)
    curves = oc.closed_share_curves(img, SCAN_UM, w, region)
    floor = oc.floor_measures(img, region, w, SCAN_UM)
    found = dict(read_scan())
    found["region_pixels"] = float(region.sum())
    found["crest_pixels"] = float(crest["crest"].sum())
    for key in ("length_mm_per_mm2", "ends_per_mm", "share_in_links", "piece_weighted_um"):
        found[f"line_set_0p3_{key}"] = lines[key]
    for key in ("length_mm_per_mm2", "ends_per_mm", "cells_per_mm2", "cell_area_median_um2"):
        found[f"tracer_{key}"] = traced[key]
    found["closed_at_0p4"] = curves["closed"][oc.CURVE_CUTS.index(0.4)]
    found["closed_close1_at_0p4"] = curves["closed_close1"][oc.CURVE_CUTS.index(0.4)]
    for key in ("enlarged_closed", "cut_of_half_closed", "closed_mean_over_cuts"):
        found[key] = curves[key]
    found["closed_at_a_bright_share_of_0p3"] = curves["closed_at_fraction"][1]
    for key in ("floor_grain", "floor_level_p90", "specks_per_mm2_0.4"):
        found[key] = floor[key]
    ahead = oc.ahead_of_ends(crest, lines, SCAN_UM)
    found["ahead_within_60um"] = ahead["ahead_within_60um"]
    found["side_within_60um"] = ahead["side_within_60um"]
    found["alignment_between"] = oc.alignment(crest, lines, SCAN_UM)["alignment_between"]
    found["spacing_median_um"] = oc.spacing(crest, lines, SCAN_UM)["spacing_median_um"]
    return found


def test_the_measures_are_the_ones_that_real_pictures_were_read_with() -> None:
    picture = synthetic_scan()["img"].astype(np.uint8)
    assert hashlib.sha256(picture.tobytes()).hexdigest() == REFERENCE_SCAN_SHA256, (
        "The synthetic scan is not the picture that the held numbers were measured on: "
        "the generator draws other numbers, the picture is built otherwise, or a numerical "
        "library rounds a pixel to another grey level (see REFERENCE_SCAN_SHA256)."
    )
    measured = measured_reference()
    assert len(REFERENCE_NUMBERS) >= 30 and set(REFERENCE_NUMBERS) == set(measured)
    moved = {
        key: (measured[key], value)
        for key, value in REFERENCE_NUMBERS.items()
        if not np.isclose(measured[key], value, rtol=1e-6, atol=1e-9)
    }
    assert not moved, f"measured against held: {moved}"


# ----------------------------------------------------------------------------
# the region of a scan
# ----------------------------------------------------------------------------
def test_the_bed_of_a_scan_is_measured_in_its_parafovea() -> None:
    """The region is the ring from 0.5 to 1.4 mm about the centre of the zone, without
    the wide vessels and 30 um beside them, the zone and 20 um round it, and four
    pixels along the frame."""
    scan = synthetic_scan()
    img, (row, col, _) = scan["img"], scan["hole"]

    region = parafovea_of_the_scan()

    assert region.dtype == bool and region.shape == img.shape
    rr, cc = np.indices(img.shape)
    from_the_zone_um = np.hypot(rr - row, cc - col) * SCAN_UM
    # the measures find the centre of the planted zone within a few pixels
    assert from_the_zone_um[region].min() > 500.0 - 6 * SCAN_UM
    assert from_the_zone_um[region].max() < 1400.0 + 6 * SCAN_UM
    ring = (from_the_zone_um >= 500.0 + 6 * SCAN_UM) & (
        from_the_zone_um <= 1400.0 - 6 * SCAN_UM
    )
    frame = np.ones(img.shape, dtype=bool)
    frame[4:-4, 4:-4] = False
    assert not region[frame].any()
    # no wide vessel, and nothing within 30 um of one, less a pixel for its edge
    to_a_wide_vessel_um = ndimage.distance_transform_edt(scan["wide"] < 0.5) * SCAN_UM
    assert to_a_wide_vessel_um[region].min() > 30.0 - SCAN_UM
    # and all of the ring that lies well away from them
    kept = ring & ~frame & (to_a_wide_vessel_um > 30.0 + 2 * SCAN_UM)
    assert region[kept].all() and kept.sum() > 0.8 * ring.sum()
    assert oc.PARAFOVEA_UM == (500.0, 1400.0)
    assert (oc.FRAME_PX, oc.WIDE_MARGIN_UM, oc.ZONE_MARGIN_UM) == (4, 30.0, 20.0)


def test_the_region_is_found_with_the_fixed_rules_of_the_measures() -> None:
    """Wide vessels, vessel mask and zone are those that the measures of a picture find,
    and the region is what those measures leave of a picture for its capillary ridges,
    inside the ring."""
    img = synthetic_scan()["img"]
    valid = np.ones(img.shape, dtype=bool)
    aux = om.measure_picture(img, SCAN_UM, valid)["_aux"]
    assert aux["zone"]["ok"] and aux["wide"] is not None
    rr, cc = np.indices(img.shape)
    from_the_zone_um = np.hypot(rr - aux["zone"]["row"], cc - aux["zone"]["col"]) * SCAN_UM
    ring = (from_the_zone_um >= 500.0) & (from_the_zone_um <= 1400.0)
    left_out = np.zeros(img.shape, dtype=bool)
    left_out[:4] = left_out[-4:] = left_out[:, :4] = left_out[:, -4:] = True
    left_out |= ndimage.distance_transform_edt(~aux["wide"]["mask"]) * SCAN_UM < 30.0
    left_out |= ndimage.binary_dilation(aux["zone"]["region"], iterations=2)
    assert int(round(20.0 / SCAN_UM)) == 2

    assert np.array_equal(parafovea_of_the_scan(), ring & ~left_out)

    # a zone of 260 um lies inside the ring with its margin: the margin of the zone
    # takes nothing here, and does where the ring begins nearer
    assert not (ring & ndimage.binary_dilation(aux["zone"]["region"], iterations=2)).any()


def test_the_region_serves_every_slab_and_minds_the_mask_of_the_picture() -> None:
    img = synthetic_scan()["img"]
    region = parafovea_of_the_scan()

    # What does not belong to the picture does not belong to the region. The wide
    # vessels and the zone are then found on the rest of the picture, which can move the
    # edge of the region by a pixel elsewhere.
    valid = np.ones(img.shape, dtype=bool)
    valid[200:240, 150:200] = False
    masked = oc.parafovea(img, SCAN_UM, valid)
    assert (region & ~valid).sum() > 1000 and not masked[~valid].any()
    assert (masked ^ (region & valid)).sum() < 0.01 * region.sum()
    # the icon of the slab of an AngioVue lies outside the ring of a scan of 3 mm
    icon = om.valid_mask("angiovue_3mm", img.shape)
    assert not icon.all() and np.array_equal(oc.parafovea(img, SCAN_UM, icon), region)
    assert not oc.parafovea(img, SCAN_UM, np.zeros(img.shape, dtype=bool)).any()
    # a deeper slab is read in the region of the superficial picture of its scan
    rng = np.random.default_rng(3)
    deep = np.round(40.0 + 60.0 * rng.random(img.shape))
    in_the_region = oc.continuity(deep, SCAN_UM, region)
    assert in_the_region["floor_level"] != oc.continuity(deep, SCAN_UM)["floor_level"]


def test_without_a_zone_the_region_is_counted_from_the_middle_of_the_picture() -> None:
    rng = np.random.default_rng(31)
    noise = np.round(48.0 * (0.5 + rng.random((200, 240))))
    valid = np.ones(noise.shape, dtype=bool)
    v = float(np.percentile(ndimage.gaussian_filter(noise, om.WIDE_SMOOTH_PX), 99.5))
    assert om.wide_vessels(noise, 10.0, valid) is None
    assert not om.avascular_zone(om.vessel_mask(noise, valid, v), 10.0, valid)["ok"]

    region = oc.parafovea(noise, 10.0)

    rr, cc = np.indices(noise.shape)
    from_the_middle_um = np.hypot(rr - 100, cc - 120) * 10.0
    expected = (from_the_middle_um >= 500.0) & (from_the_middle_um <= 1400.0)
    expected[:4] = expected[-4:] = expected[:, :4] = expected[:, -4:] = False
    assert region.any() and np.array_equal(region, expected)


# ----------------------------------------------------------------------------
# the tracer, and the measures of a tracing
# ----------------------------------------------------------------------------
def test_the_tracer_draws_the_lines_above_a_quarter_of_the_white() -> None:
    """Straight lines of 20 um at 0.6, 0.4 and 0.2 of the white: the tracer draws the
    centre lines of the first two, within a pixel, and leaves the third, which the
    smoothing with half a pixel reads at 0.18."""
    shape = (150, 200)
    axes = {0.6: (30, 20, 30, 180), 0.4: (75, 20, 95, 180), 0.2: (125, 20, 125, 180)}
    with np.errstate(under="ignore"):
        img = sum(
            share * WHITE * line(shape, (r0, c0), (r1, c1))
            for share, (r0, c0, r1, c1) in axes.items()
        )
    img[:3] = WHITE  # the white of the picture: a bar along the frame
    region = np.zeros(shape, dtype=bool)
    region[8:-8, 8:-8] = True
    assert oc.white(img) == WHITE and oc.TRACER_CUT == 0.25 and oc.TRACER_LEAST_UM == 0.0

    drawn = oc.trace(img, UM, region)

    planted = np.zeros(shape, dtype=bool)
    for share, (r0, c0, r1, c1) in axes.items():
        if share >= 0.25:
            planted |= distance_to_segment(shape, (r0, c0), (r1, c1)) <= 0.5
    planted &= region
    assert drawn.dtype == bool and not drawn[~region].any()
    assert not drawn[115:135].any() and drawn[20:40].any() and drawn[65:105].any()
    agreed = oc.agreement(drawn, planted, 1.0)
    assert agreed["a_in_b"] > 0.97 and agreed["b_in_a"] > 0.97 and agreed["f1"] > 0.97
    # one pixel wide: a line of 160 px of the region is 160 to 170 pixels of the drawing
    assert 2 * 160 <= drawn.sum() <= 2 * 170
    # the drawing is the line set at the cut, and other cuts draw more and less
    crest = oc.crests(img, UM, region)
    by_hand = oc.prune_twigs(crest["crest"] & (crest["brightness"] >= 0.25 * WHITE) & region)
    assert np.array_equal(drawn, by_hand)
    assert np.array_equal(oc.trace(img, UM, region, crest=crest), drawn)
    assert oc.trace(img, UM, region, cut=0.15)[115:135].any()
    assert not oc.trace(img, UM, region, cut=0.45)[65:105].any()
    # a cut and a least length of 0 are taken: every crest of the region is drawn
    every = oc.trace(img, UM, region, cut=0, least_um=0)
    assert every[115:135].any() and not (drawn & ~every).any()
    assert np.array_equal(oc.trace(img, UM, region, w=2 * WHITE, cut=0.125), drawn)
    # a picture without a white has no drawing
    assert not oc.trace(np.zeros(shape), UM).any()


def test_the_tracer_drops_the_pieces_that_are_shorter_than_it_is_told() -> None:
    shape = (120, 200)
    with np.errstate(under="ignore"):
        img = 150.0 * np.maximum(
            line(shape, (30, 20), (30, 180)), line(shape, (80, 60), (80, 66))
        )
    whole = oc.trace(img, UM, w=250.0)
    assert whole[25:35].any() and whole[75:85].any()

    long_ones = oc.trace(img, UM, w=250.0, least_um=200.0)

    assert np.array_equal(long_ones[25:35], whole[25:35]) and not long_ones[75:85].any()
    # by the pixels of a piece times the size of a pixel
    piece = np.zeros((20, 40), dtype=bool)
    piece[5, 5:15] = True
    piece[12, 5:8] = True
    assert oc.remove_short(piece, 10.0, 0.0) is piece
    assert np.array_equal(oc.remove_short(piece, 10.0, 30.0), piece)
    assert oc.remove_short(piece, 10.0, 31.0).sum() == 10
    assert not oc.remove_short(piece, 10.0, 101.0).any()


def test_a_tracing_is_measured_as_a_drawing_with_one_pen() -> None:
    """A square net drawn by hand with strokes three pixels wide: its centre lines are
    the lines of the net, and drawn again with a pen of two pixels they close cells
    that are two pixels narrower than the pitch."""
    shape, pitch = (203, 203), 20
    net = np.zeros(shape, dtype=bool)
    net[11::pitch, 11:192] = True
    net[11:192, 11::pitch] = True
    by_hand = ndimage.binary_dilation(net, structure=oc.EIGHT)

    lines = oc.centre_lines(by_hand)
    found = oc.tracing_measures(lines, UM)

    # the skeleton of a stroke rounds the four outer corners of the net by a pixel each
    corners = [(11, 11), (11, 191), (191, 11), (191, 191)]
    assert not lines[~net].any()
    assert list(zip(*(index.tolist() for index in np.nonzero(net & ~lines)))) == corners
    cells, cell_px = 9 * 9, (pitch - 2) ** 2
    area_mm2 = shape[0] * shape[1] * UM * UM * 1e-6
    drawn = oc.redraw(lines)
    assert np.array_equal(oc.PEN, np.ones((2, 2), dtype=bool)) and drawn.sum() > lines.sum()
    assert found["drawn_fraction"] == pytest.approx(drawn.mean())
    assert found["cells_per_mm2"] == pytest.approx(cells / area_mm2)
    assert found["cell_area_median_um2"] == found["cell_area_mean_um2"] == cell_px * UM * UM
    assert found["share_of_picture_in_cells"] == pytest.approx(cells * cell_px / net.size)
    assert found["share_of_ground_in_cells"] == pytest.approx(
        cells * cell_px / (~drawn).sum()
    )
    assert found["cell_elongation_median"] == pytest.approx(1.0)
    # the lines themselves: 20 lines of 180 px less the four corners, where one diagonal
    # step stands for two straight ones; one piece without an end, all in links
    assert found["length_mm_per_mm2"] * found["area_mm2"] == pytest.approx(
        (20 * 180 + 1 - 4 * (2 - np.sqrt(2.0))) * UM * 1e-3
    )
    assert found["ends_per_mm"] == 0.0 and found["largest_piece_share"] == 1.0
    assert found["share_in_links"] == pytest.approx(1.0)
    assert not any(name.startswith("_") for name in found)
    # of any size: the cell of a tracing may be larger than a closed cell of a picture
    square = np.zeros((80, 80), dtype=bool)
    square[8, 8:41] = square[40, 8:41] = square[8:41, 8] = square[8:41, 40] = True
    one_cell = oc.tracing_measures(square, UM)
    assert one_cell["cell_area_median_um2"] == 30 * 30 * UM * UM > oc.CELL_MOST_UM2
    assert one_cell["cells_per_mm2"] == pytest.approx(1 / 0.64)
    assert oc.closed_cells(oc.redraw(square), UM)["share"] == 0.0


def test_a_drawing_of_0_and_1_is_measured_as_the_drawing_of_truth_values_that_it_is() -> None:
    """The doors of a drawing take what a file of a tracing holds: truth values, or the
    numbers 0 and 1 of any type. A tolerance and a margin of 0 are taken too."""
    net = np.zeros((83, 83), dtype=bool)
    net[11::20, 11:72] = True
    net[11:72, 11::20] = True
    region = np.zeros(net.shape, dtype=bool)
    region[5:78, 5:78] = True
    of_truth = oc.tracing_measures(net, UM, region)
    assert of_truth["cells_per_mm2"] > 0 and of_truth["ends_per_mm"] == 0.0
    for kind in (np.uint8, np.int64, np.float32, np.float64):
        of_numbers = oc.tracing_measures(net.astype(kind), UM, region.astype(kind))
        assert of_numbers == of_truth, kind
    as_lists = oc.tracing_measures(net.tolist(), UM, region.tolist(), margin_px=np.int64(2))
    assert as_lists == of_truth
    assert oc.tracing_measures(net, UM, region, 0)["area_mm2"] > of_truth["area_mm2"]

    shifted = np.roll(net, 1, axis=0)
    agreed = oc.agreement(net, shifted, 1.0)
    assert 0.0 < oc.agreement(net, shifted, 0)["f1"] < agreed["f1"] == 1.0
    assert (
        oc.agreement(net.astype(np.uint8), shifted.astype(float), np.float64(1.0)) == agreed
    )


def a_drawing() -> np.ndarray:
    """A drawing of one line of 50 pixels on a grid of 40 by 60."""
    drawn = np.zeros((40, 60), dtype=bool)
    drawn[10, 5:55] = True
    return drawn


def test_two_drawings_agree_by_the_share_of_each_that_lies_near_the_other() -> None:
    a = np.zeros((40, 60), dtype=bool)
    a[10, 5:55] = True
    shifted = np.roll(a, 2, axis=0)
    half = a.copy()
    half[:, 30:] = False

    assert oc.agreement(a, a, 0.0) == {"a_in_b": 1.0, "b_in_a": 1.0, "f1": 1.0}
    assert oc.agreement(a, shifted, 1.0) == {"a_in_b": 0.0, "b_in_a": 0.0, "f1": 0.0}
    assert oc.agreement(a, shifted, 2.0)["f1"] == 1.0
    partly = oc.agreement(half, a, 1.0)
    assert partly["a_in_b"] == 1.0 and partly["b_in_a"] == pytest.approx(26 / 50)
    assert partly["f1"] == pytest.approx(2 * 0.52 / 1.52)
    nothing = oc.agreement(a, np.zeros_like(a), 1.0)
    assert all(np.isnan(value) for value in nothing.values())


# ----------------------------------------------------------------------------
# the limits of the measures, on planted nets
# ----------------------------------------------------------------------------
def free_ends_at(net: dict[str, Any], cut: float) -> float:
    """The free ends of the line set of a planted net at a cut, as a share of the white."""
    region = region_of(net)
    crest = oc.crests(net["img"], UM, region, WHITE)
    lines = oc.line_set(crest, cut * WHITE, region, UM)
    return lines["ends_per_mm2"] * lines["area_mm2"]


def test_a_gap_is_two_free_ends_in_a_coarse_net_and_none_in_a_bed_of_real_meshes() -> None:
    """Forty gaps of three pixels in the walls of a net. With meshes of 200 um each gap
    is two free ends. With meshes of 80 um, the size of the meshes of a real bed, what
    is left of a wall beside a gap is a stub of two pixels at a junction, which is
    taken off as a twig: the free ends do not see such a gap."""
    coarse = planted_net(7, levels=(0.55, 0.55), pitch=20, gaps=40)
    fine = planted_net(7, levels=(0.55, 0.55), pitch=8, gaps=40)
    assert coarse["gapped"].sum() == fine["gapped"].sum() == 40

    assert free_ends_at(coarse, 0.4) == pytest.approx(80.0, rel=0.08)
    assert free_ends_at(fine, 0.4) < 0.1 * 80.0
    assert free_ends_at(planted_net(7, levels=(0.55, 0.55), pitch=20), 0.4) == 0.0
    # the closed share sees a gap of either kind: two cells that it joins are one, and
    # in the coarse net the two together are too large for a closed cell
    for net in (coarse, fine):
        whole = planted_net(7, levels=(0.55, 0.55), pitch=net["pitch"])
        closed, with_gaps = (
            oc.closed_cells(each["img"] >= 0.4 * WHITE, UM) for each in (whole, net)
        )
        assert with_gaps["per_mm2"] < closed["per_mm2"]
    assert 2 * 19 * 19 * UM * UM > oc.CELL_MOST_UM2 > 19 * 19 * UM * UM


def test_noise_breaks_crests_where_the_picture_does_not_dip() -> None:
    """The same forty gaps under a noise of 0.05 of the white: the line set has more free
    ends than were planted, by a tenth to a half."""
    quiet = planted_net(7, levels=(0.55, 0.55), pitch=20, gaps=40)
    noisy = planted_net(7, levels=(0.55, 0.55), pitch=20, gaps=40, noise=0.05)

    assert free_ends_at(quiet, 0.4) == pytest.approx(80.0, rel=0.08)
    assert 1.1 * 80.0 < free_ends_at(noisy, 0.4) < 1.5 * 80.0


def test_a_smooth_line_reads_some_beading_where_it_is_turned_against_the_grid() -> None:
    """A line of 2 mm that is as bright at one place as at another. Along the rows or
    the columns it reads next to no beading. Turned against the grid its crest steps
    from row to row, and the brightness on a crest pixel goes up and down with the
    distance of its centre from the axis: a beading of 0.03 to 0.07 that the line does
    not have."""
    shape = (260, 260)
    region = np.ones(shape, dtype=bool)
    white = 200.0

    def beading_at(degrees: float) -> float:
        along = 100.0 * np.array([np.sin(np.radians(degrees)), np.cos(np.radians(degrees))])
        img = 0.6 * white * line(shape, 130.0 - along, 130.0 + along)
        crest = oc.crests(img, UM, region, white)
        strand_list = oc.strands(crest["crest"], crest["brightness"])
        return oc.beading(strand_list, crest["brightness"], white)["bead_cv"]

    assert beading_at(0.0) < 0.01 and beading_at(90.0) < 0.01
    turned = [beading_at(degrees) for degrees in (5.0, 10.0, 17.0, 22.5, 30.0, 45.0, 60.0)]
    assert 0.025 < min(turned) and max(turned) < 0.075


# ----------------------------------------------------------------------------
# small sets of lines, drawn by hand
# ----------------------------------------------------------------------------
def drawn_by_hand(rows: Sequence[str]) -> np.ndarray:
    """A set of pixels from rows of text, a pixel where a row has '#'."""
    return np.array([[mark == "#" for mark in row] for row in rows])


def test_a_set_of_lines_is_as_long_as_its_steps_and_one_pixel_for_every_piece() -> None:
    lone = drawn_by_hand(["....", ".#..", "...."])
    straight = drawn_by_hand([".....", ".###.", "....."])
    diagonal = drawn_by_hand(["#....", ".#...", "..#..", "...#."])
    corner = drawn_by_hand(["#....", "#....", "###.."])
    ring = drawn_by_hand([".....", ".###.", ".#.#.", ".###.", "....."])

    def of(lines: np.ndarray) -> tuple[float, float, float]:
        """Length in pixels, free ends and pieces of a set, without a margin."""
        found = oc.set_measures(lines, None, 1000.0, margin_px=0)
        area = found["area_mm2"]
        return (
            found["length_mm_per_mm2"] * area,
            found["ends_per_mm2"] * area,
            found.get("pieces_per_mm2", 0.0) * area,
        )

    assert of(lone) == pytest.approx((1.0, 2.0, 1.0))  # a lone pixel has two free ends
    assert of(straight) == pytest.approx((3.0, 2.0, 1.0))
    assert of(diagonal) == pytest.approx((3 * np.sqrt(2.0) + 1.0, 2.0, 1.0))
    # round a corner the two straight steps count, not the diagonal across it
    assert of(corner) == pytest.approx((5.0, 2.0, 1.0))
    assert of(ring) == pytest.approx((9.0, 0.0, 1.0))
    two = np.zeros((9, 9), dtype=bool)
    two[1, 1:4] = two[6, 2:8] = True
    assert of(two) == pytest.approx((9.0, 4.0, 2.0))
    found = oc.set_measures(two, None, 1000.0, margin_px=0)
    assert found["largest_piece_share"] == pytest.approx(6 / 9)
    assert found["share_in_islands"] == pytest.approx(1.0) and found["pixels"] == 9
    # what the margin of the region cuts off is not counted: the ends at the frame
    across = np.zeros((9, 9), dtype=bool)
    across[4] = True
    inside = oc.set_measures(across, None, 1000.0)
    assert inside["ends_per_mm2"] == 0.0 and inside["area_mm2"] == pytest.approx(25.0)
    assert inside["length_mm_per_mm2"] * inside["area_mm2"] == pytest.approx(6.0)
    empty = oc.set_measures(np.zeros((9, 9), dtype=bool), None, 1000.0)
    assert empty["length_mm_per_mm2"] == 0.0 and np.isnan(empty["ends_per_mm"])
    assert "_set" not in empty and oc.ahead_of_ends({}, empty, 1000.0) == {}
    assert oc.alignment({}, empty, 1000.0) == {} and oc.spacing({}, empty, 1000.0) == {}


def test_pixels_are_joined_along_rows_and_columns_and_across_an_empty_corner() -> None:
    lines = drawn_by_hand(["##.", ".#.", "..#"])

    rows, cols, table = oc.neighbour_table(lines)

    assert list(zip(rows.tolist(), cols.tolist())) == [(0, 0), (0, 1), (1, 1), (2, 2)]
    joined = [sorted(row[row >= 0].tolist()) for row in table]
    # (0, 0) and (1, 1) are not joined across the corner that (0, 1) fills
    assert joined == [[1], [0, 2], [1, 3], [2]]
    assert (table[:, :4] >= 0).sum() == 4 and (table[:, 4:] >= 0).sum() == 2
    degree = (table >= 0).sum(axis=1)
    assert oc.stretches_of(table, degree).tolist() == [1, 1, 1, 1]
    # the pixels of a fork belong to no stretch
    fork = drawn_by_hand(["..#..", "..#..", "#####", "....."])
    _, _, table = oc.neighbour_table(fork)
    degree = (table >= 0).sum(axis=1)
    stretch = oc.stretches_of(table, degree)
    assert (degree == 3).sum() == 1 and stretch[degree == 3].tolist() == [0]
    assert len(set(stretch[degree < 3].tolist())) == 3


def test_a_twig_of_one_or_two_pixels_at_a_junction_is_taken_off() -> None:
    spine = np.zeros((12, 30), dtype=bool)
    spine[8, 2:28] = True
    one, two, three = spine.copy(), spine.copy(), spine.copy()
    one[7, 8] = True
    two[6:8, 15] = True
    three[5:8, 22] = True

    assert np.array_equal(oc.prune_twigs(one), spine)
    assert np.array_equal(oc.prune_twigs(two), spine)
    assert np.array_equal(oc.prune_twigs(three), three)
    assert np.array_equal(oc.prune_twigs(spine), spine)
    assert not oc.prune_twigs(np.zeros((4, 4), dtype=bool)).any()


def test_a_strand_goes_straight_on_through_a_crossing_and_ends_at_a_sharp_turn() -> None:
    cross = np.zeros((41, 41), dtype=bool)
    cross[20, 2:39] = True
    cross[2:39, 20] = True

    strands = oc.strands(cross)

    long_ones = [path for path in strands if len(path) > 30]
    assert len(long_ones) == 2
    for path in long_ones:
        assert len(path) == 37 and (np.ptp(path[:, 0]) == 0 or np.ptp(path[:, 1]) == 0)
        assert np.abs(np.diff(path, axis=0)).sum(axis=1).max() == 1
    numbers = oc.strand_image(strands, cross.shape)
    assert numbers[~cross].max() == 0 and numbers[cross].min() >= 1
    # a line that meets another at a right angle ends there
    tee = np.zeros((41, 41), dtype=bool)
    tee[20, 2:39] = True
    tee[2:20, 20] = True
    lengths = sorted(len(path) for path in oc.strands(tee))
    assert lengths[-1] == 37 and 15 <= lengths[-2] <= 18
    assert oc.strands(np.zeros((5, 5), dtype=bool)) == [] and oc.TURN_LIMIT_DEG == 55.0


def test_a_closed_cell_does_not_touch_the_frame_and_has_the_area_of_a_cell() -> None:
    bright = np.zeros((40, 60), dtype=bool)
    bright[10, 10:31] = bright[30, 10:31] = True
    bright[10:31, 10] = bright[10:31, 30] = True

    found = oc.closed_cells(bright, 10.0, detail=True)

    ground = (~bright).sum()
    assert found["share"] == pytest.approx(19 * 19 / ground)
    assert found["per_mm2"] == pytest.approx(1 / (40 * 60 * 1e-4))
    assert found["areas_um2"].tolist() == [19 * 19 * 100.0]
    assert found["median_elongation"] == pytest.approx(1.0)
    assert found["ground_share"] == pytest.approx(ground / bright.size)
    # too small and too large for a cell, by the limits that are given
    assert oc.closed_cells(bright, 10.0, least_um2=36200.0)["share"] == 0.0
    assert oc.closed_cells(bright, 10.0, most_um2=36000.0)["share"] == 0.0
    assert (oc.CELL_LEAST_UM2, oc.CELL_MOST_UM2) == (265.0, 66000.0)
    # a hole in the wall, and a wall that the frame closes
    leaking = bright.copy()
    leaking[20, 30] = False
    assert oc.closed_cells(leaking, 10.0)["share"] == 0.0
    at_the_frame = np.zeros((40, 60), dtype=bool)
    at_the_frame[20, :21] = at_the_frame[:21, 20] = True
    assert oc.closed_cells(at_the_frame, 10.0)["share"] == 0.0
    # across a corner the ground does not hang together: a wall without its four corner
    # pixels closes its cell all the same
    corners = bright.copy()
    corners[[10, 10, 30, 30], [10, 30, 10, 30]] = False
    assert not corners[10, 10] and corners[10, 11] and corners[11, 10]
    assert oc.closed_cells(corners, 10.0)["share"] == pytest.approx(
        19 * 19 / (~corners).sum()
    )
    assert oc.closed_cells(np.ones((8, 8), dtype=bool), 10.0)["share"] == 0.0


def test_runs_and_gaps_are_read_along_a_strand() -> None:
    """A strand along a row with four runs at grey 100 and, between them, gaps of grey
    50, 10 and 75: the runs and gaps are as long as their pixels, the depth of a gap is
    its brightness over that of the runs beside it, the depth of a picture the median
    over its gaps, and the run that holds a random point of the visible line the mean
    of the runs weighted by their lengths. A dim stretch at the end of a strand is no
    gap, and a diagonal step is as long as the diagonal of a pixel."""
    along = [100.0] * 6 + [50.0] * 2 + [100.0] * 5 + [10.0] * 4 + [100.0] * 3
    along += [75.0] * 3 + [100.0] * 4 + [20.0] * 3
    brightness = np.zeros((12, 40))
    brightness[5, : len(along)] = along
    strand = np.column_stack([np.full(len(along), 5), np.arange(len(along))])

    found = oc.runs_and_gaps([strand], brightness, 80.0, UM)

    assert found["runs"].tolist() == [60.0, 50.0, 30.0, 40.0]
    assert found["gaps"].tolist() == [20.0, 40.0, 30.0]
    assert found["gap_depths"] == pytest.approx([0.5, 0.1, 0.75])
    read = oc.summarise_runs(found, 0.5, UM)
    assert read["run_weighted_um"] == pytest.approx((3600 + 2500 + 900 + 1600) / 180)
    assert read["run_mean_um"] == 45.0 and read["run_median_um"] == 45.0
    assert read["gap_depth_median"] == pytest.approx(0.5) != pytest.approx(1.35 / 3)
    assert read["gap_median_um"] == 30.0 and read["gap_mean_um"] == 30.0
    assert read["gaps_per_run"] == 0.75 and read["runs_per_mm2"] == 8.0
    assert read["run_share_under_60um"] == pytest.approx(120 / 180)
    assert read["gap_share_under_30um"] == pytest.approx(1 / 3)
    # a strand that steps diagonally, bright all along
    diagonal = np.column_stack([np.arange(5), np.arange(5)])
    slanted = oc.runs_and_gaps([diagonal], np.full((12, 40), 100.0), 80.0, UM)
    assert slanted["runs"] == pytest.approx([(4 * np.sqrt(2.0) + 1.0) * UM])
    assert len(slanted["gaps"]) == 0
    # a strand that is nowhere bright has no run, and a picture without runs no numbers
    nothing = oc.runs_and_gaps([strand], brightness, 200.0, UM)
    assert len(nothing["runs"]) == 0 and len(nothing["gaps"]) == 0
    assert oc.summarise_runs(nothing, 0.5, UM) == {"runs_per_mm2": 0.0, "gaps_per_run": 0.0}


def test_the_beading_is_read_on_strands_that_are_long_and_bright_enough() -> None:
    """A strand whose brightness goes up and down by a tenth from pixel to pixel, about
    100. Its running mean over nine pixels is that of five pixels of the one kind and
    four of the other, so what is left is eight ninths of the tenth: the beading. A
    strand is read from 17 pixels on, and from a mean brightness of 0.3 of the white."""

    def beaded(row: int, pixels: int, mean: float) -> np.ndarray:
        brightness[row, :pixels] = mean * (1.0 + 0.1 * (-1.0) ** np.arange(pixels))
        return np.column_stack([np.full(pixels, row), np.arange(pixels)])

    brightness = np.zeros((12, 60))
    long_one = beaded(0, 40, 100.0)
    just_too_short, just_long_enough = beaded(2, 16, 100.0), beaded(4, 17, 100.0)
    too_dim, bright_enough = beaded(6, 40, 59.0), beaded(8, 40, 61.0)

    read = oc.beading([long_one], brightness, 200.0)

    assert read["bead_strands"] == 1 and read["bead_pixels"] == 40 - 8
    assert read["bead_cv"] == pytest.approx(0.1 * 8 / 9)
    assert read["bead_r1"] == pytest.approx(-1.0) and read["bead_r2"] == pytest.approx(1.0)
    assert oc.BEAD_LEAST_PX == 17 and oc.BEAD_LEAST_MEAN == 0.3
    assert oc.beading([just_too_short], brightness, 200.0) == {
        "bead_strands": 0,
        "bead_pixels": 0,
    }
    assert oc.beading([just_long_enough], brightness, 200.0)["bead_pixels"] == 17 - 8
    assert oc.beading([too_dim], brightness, 200.0)["bead_strands"] == 0
    assert oc.beading([bright_enough], brightness, 200.0)["bead_strands"] == 1
    # the strands of a picture are read as one, pooled by their pixels: the root of the
    # mean square of what is left, over the mean brightness, of all that count
    together = oc.beading(
        [long_one, just_too_short, just_long_enough, too_dim, bright_enough],
        brightness,
        200.0,
    )
    assert together["bead_strands"] == 3 and together["bead_pixels"] == 32 + 9 + 32
    left = 0.1 * 8 / 9
    mean_square = ((32 + 9) * (100.0 * left) ** 2 + 32 * (61.0 * left) ** 2) / 73
    mean = (32 * 100.0 + (5 * 110.0 + 4 * 90.0) + 32 * 61.0) / 73
    assert together["bead_cv"] == pytest.approx(np.sqrt(mean_square) / mean)


def test_the_floor_is_the_sixth_darkest_of_the_25_pixels_about_a_place() -> None:
    """The level of the floor at a place is the 20th percentile of the lightly smoothed
    picture in the 5 x 5 pixels about it: of 25 values the sixth from below. A picture
    that repeats one tile of 5 x 5 pixels, each with a grey of its own, holds the same 25
    values in every window, so the floor of every place is one number."""
    rows, columns = np.indices((60, 60))
    tile = 5 * ((2 * rows) % 5) + (3 * columns + rows) % 5
    assert sorted(tile[:5, :5].ravel().tolist()) == list(range(25))
    assert np.array_equal(tile[5:, :], tile[:-5, :]) and np.array_equal(
        tile[:, 5:], tile[:, :-5]
    )
    picture = 10.0 * tile
    inner = np.zeros(picture.shape, dtype=bool)
    inner[10:-10, 10:-10] = True

    found = oc.floor_measures(picture, inner, 200.0, UM)

    in_a_window = np.sort(ndimage.gaussian_filter(picture, 0.5)[20:25, 20:25].ravel())
    assert found["floor_level"] == pytest.approx(in_a_window[5] / 200.0, rel=1e-12)
    assert found["floor_level_p10"] == found["floor_level_p90"] == found["floor_level"]
    assert in_a_window[4] < 0.97 * in_a_window[5] and in_a_window[5] < 0.97 * in_a_window[6]
    # the grey itself is read without the smoothing: its quartiles are those of the tile
    assert found["grey_p50"] == pytest.approx(120.0 / 200.0)
    assert found["black_share"] == pytest.approx(1 / 25)


def test_the_cut_is_the_largest_at_which_a_curve_still_holds_a_level() -> None:
    x = np.array([0.2, 0.3, 0.4, 0.5])

    assert oc.crossing_down(x, np.array([20.0, 18.0, 12.0, 4.0]), 15.0) == pytest.approx(0.35)
    assert oc.crossing_down(x, np.array([20.0, 18.0, 12.0, 4.0]), 18.0) == pytest.approx(0.3)
    # never that high: no cut; still that high at the end: the last cut
    assert np.isnan(oc.crossing_down(x, np.array([9.0, 8.0, 7.0, 6.0]), 15.0))
    assert oc.crossing_down(x, np.array([30.0, 25.0, 20.0, 16.0]), 15.0) == 0.5
    assert oc.LENGTH_CUTS == tuple(round(0.15 + 0.05 * step, 2) for step in range(13))


# ----------------------------------------------------------------------------
# nothing tells a measure what kind of picture it reads
# ----------------------------------------------------------------------------
SAYS_WHAT_A_PICTURE_IS = {
    "real",
    "is_real",
    "rendered",
    "is_rendered",
    "synthetic",
    "simulated",
    "source",
    "origin",
    "provenance",
    "path",
    "paths",
    "file",
    "files",
    "filename",
    "file_name",
    "folder",
    "directory",
    "url",
    "preset",
    "device",
}
OPENS_A_FILE = {
    "open",
    "imread",
    "load",
    "loadtxt",
    "genfromtxt",
    "fromfile",
    "memmap",
    "read_parquet",
    "read_csv",
    "read_json",
    "read_text",
    "read_bytes",
    "glob",
    "rglob",
    "iterdir",
    "listdir",
    "scandir",
    "walk",
    "urlopen",
    "urlretrieve",
}
# What the module loads: of the package the measures of a picture alone, of which it
# takes the rules for wide vessels and the zone, the enlarged picture, the robust SD
# and the record of a quantity.
IMPORTED = {
    "__future__",
    "collections.abc",
    "functools",
    "typing",
    "numpy",
    "scipy",
    "scipy.sparse",
    "scipy.sparse.csgraph",
    "scipy.spatial",
    "skimage.morphology",
    "vivarium_eye_vessels.vnv.octa_measures",
}
# The names that the module gives to others, in the order in which it defines them. A
# name more or a name less is a decision about what a fit and a report may build on, and
# is made here too.
PUBLIC = (
    "LINE_MM_PER_MM2",
    "LENGTH_CUTS",
    "CURVE_CUTS",
    "SPECK_CUTS",
    "BRIGHT_SHARES",
    "CELL_LEAST_UM2",
    "CELL_MOST_UM2",
    "CREST_SIGMA_UM",
    "CREST_CURVATURE",
    "WELD_REACH_PX",
    "WELD_KEEP",
    "WELD_LEAST_RATIO",
    "TURN_LIMIT_DEG",
    "AHEAD_CONE_DEG",
    "AHEAD_REACH_UM",
    "BEAD_LEAST_MEAN",
    "BEAD_WINDOW_PX",
    "BEAD_LAGS",
    "BEAD_LEAST_PX",
    "ALIGNMENT_LEAST_PX",
    "SPACING_REACH_UM",
    "FOUR",
    "EIGHT",
    "TRACER_CUT",
    "TRACER_LEAST_UM",
    "PEN",
    "PARAFOVEA_UM",
    "FRAME_PX",
    "WIDE_MARGIN_UM",
    "ZONE_MARGIN_UM",
    "white",
    "closed_cells",
    "closed_share_curves",
    "crossing_down",
    "neighbour_table",
    "stretches_of",
    "crests",
    "weld",
    "strands",
    "strand_image",
    "runs_and_gaps",
    "summarise_runs",
    "beading",
    "prune_twigs",
    "line_set",
    "set_measures",
    "ahead_of_ends",
    "alignment",
    "spacing",
    "floor_measures",
    "cut_for_length",
    "QUANTITIES",
    "continuity",
    "parafovea",
    "remove_short",
    "trace",
    "centre_lines",
    "redraw",
    "tracing_measures",
    "agreement",
)
# The numbers of the definitions, a second time: a change of one is a change of what every
# picture reads, and of two places.
DEFINITIONS = {
    "LINE_MM_PER_MM2": 15.0,
    "CURVE_CUTS": (0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5, 0.6, 0.7),
    "SPECK_CUTS": (0.3, 0.4, 0.5),
    "BRIGHT_SHARES": (0.2, 0.3, 0.4, 0.5),
    "CELL_LEAST_UM2": 265.0,
    "CELL_MOST_UM2": 66000.0,
    "CREST_SIGMA_UM": 10.0,
    "CREST_CURVATURE": 0.002,
    "WELD_REACH_PX": 3.2,
    "WELD_KEEP": 0.8,
    "WELD_LEAST_RATIO": 0.5,
    "TURN_LIMIT_DEG": 55.0,
    "AHEAD_CONE_DEG": 30.0,
    "AHEAD_REACH_UM": (30.0, 60.0, 80.0),
    "BEAD_LEAST_MEAN": 0.3,
    "BEAD_WINDOW_PX": 9,
    "BEAD_LAGS": 6,
    "BEAD_LEAST_PX": 17,
    "ALIGNMENT_LEAST_PX": 15,
    "SPACING_REACH_UM": 120.0,
    "TRACER_CUT": 0.25,
    "TRACER_LEAST_UM": 0.0,
    "PARAFOVEA_UM": (500.0, 1400.0),
    "FRAME_PX": 4,
    "WIDE_MARGIN_UM": 30.0,
    "ZONE_MARGIN_UM": 20.0,
}
# The numbers that a caller may give in the place of a definition, by the function that
# takes them: the limits of a closed cell (a tracing is measured without them), the
# margin of a region, the side of the blocks of the alignment, the cut and the least
# length of the tracer (which were searched for with them) and the length of line.
GIVEN_BY_THE_CALLER = {
    "closed_cells": ("least_um2", "most_um2", "detail"),
    "crests": ("region", "w", "welded"),
    "strands": ("brightness",),
    "line_set": ("margin_px", "units"),
    "set_measures": ("margin_px", "units"),
    "ahead_of_ends": ("target",),
    "alignment": ("block_um",),
    "cut_for_length": ("units", "line_mm_per_mm2"),
    "continuity": ("valid", "line_mm_per_mm2"),
    "parafovea": ("valid",),
    "trace": ("valid", "w", "cut", "least_um", "crest"),
    "tracing_measures": ("region", "margin_px"),
    "closed_share_curves": ("w", "region"),
    "white": ("valid",),
}


def test_no_function_is_told_whether_a_picture_is_real_or_rendered() -> None:
    callables = public_callables()
    assert len(callables) == 29 and {"continuity", "parafovea", "trace"} <= set(callables)
    for name, function in callables.items():
        parameters = inspect.signature(function).parameters
        assert not set(parameters) & SAYS_WHAT_A_PICTURE_IS, name
        for parameter in parameters.values():
            assert "Path" not in str(parameter.annotation), f"{name}({parameter.name})"

    # a picture, the size of its pixels, its region and the length of line: nothing else
    def given(function: Callable[..., Any]) -> list[str]:
        return list(inspect.signature(function).parameters)

    assert given(oc.continuity) == ["picture", "pixel_um", "valid", "line_mm_per_mm2"]
    assert given(oc.parafovea) == ["superficial", "pixel_um", "valid"]
    assert given(oc.trace)[:3] == ["picture", "pixel_um", "valid"]
    assert inspect.signature(oc.continuity).parameters["line_mm_per_mm2"].default == 15.0


def test_the_module_opens_no_file_and_loads_nothing_of_the_instrument() -> None:
    tree = ast.parse(Path(oc.__file__).read_text(encoding="utf-8"))
    imported, called = set(), set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            assert node.level == 0
            imported.add(node.module or "")
        elif isinstance(node, ast.Call):
            function = node.func
            called.add(
                function.attr
                if isinstance(function, ast.Attribute)
                else getattr(function, "id", "")
            )
    assert imported == IMPORTED, imported ^ IMPORTED
    assert not any(".octa." in name or name.endswith(".octa") for name in imported)
    assert not called & OPENS_A_FILE, called & OPENS_A_FILE
    # the checks see a call where there is one
    assert {"skeletonize", "gaussian_filter", "upsample_bicubic"} <= called
    # of the measures of a picture it takes what is theirs to give, by name
    taken = [
        alias.name
        for node in ast.walk(tree)
        if isinstance(node, ast.ImportFrom) and node.module.endswith("octa_measures")
        for alias in node.names
    ]
    assert sorted(taken) == [
        "Quantity",
        "WIDE_SMOOTH_PX",
        "avascular_zone",
        "robust_sd",
        "upsample_bicubic",
        "vessel_mask",
        "wide_vessels",
    ]
    assert all(not name.startswith("_") for name in taken)


def test_the_names_that_the_module_gives_to_others_are_those_of_a_list() -> None:
    names = []
    for node in ast.parse(Path(oc.__file__).read_text(encoding="utf-8")).body:
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
            names.append(node.name)
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            names.append(node.target.id)
        elif isinstance(node, ast.Assign):
            names += [target.id for target in node.targets if isinstance(target, ast.Name)]
    found = [name for name in names if not name.startswith("_")]

    assert found == list(PUBLIC), (
        f"vnv/octa_continuity.py defines {sorted(set(found) - set(PUBLIC))} more and "
        f"{sorted(set(PUBLIC) - set(found))} fewer public names than the list of this "
        "test (or in another order). A name that is the module's own begins with an "
        "underscore; a name for others is added to the list."
    )
    assert {"LINE_MM_PER_MM2", "continuity", "QUANTITIES"} <= set(PUBLIC)
    assert sorted(name for name in PUBLIC if name.islower()) == sorted(public_callables())
    # every function says what it gives
    for name, function in public_callables().items():
        assert function.__doc__ and len(function.__doc__.split()) >= 10, name


def test_the_constants_are_definitions_that_nothing_overrides() -> None:
    constants = [name for name in PUBLIC if name.isupper()]
    held_otherwise = {"LENGTH_CUTS", "FOUR", "EIGHT", "PEN", "QUANTITIES"}
    assert set(constants) == set(DEFINITIONS) | held_otherwise
    for name, value in DEFINITIONS.items():
        assert getattr(oc, name) == value and type(getattr(oc, name)) is type(value), name
    assert oc.FOUR.tolist() == [
        [False, True, False],
        [True, True, True],
        [False, True, False],
    ]
    assert oc.EIGHT.all() and oc.EIGHT.shape == (3, 3)
    # a function takes a number in the place of a definition only where the list says so
    given = {}
    for name, function in public_callables().items():
        optional = tuple(
            parameter.name
            for parameter in inspect.signature(function).parameters.values()
            if parameter.default is not inspect.Parameter.empty
        )
        if optional:
            given[name] = optional
    assert given == GIVEN_BY_THE_CALLER
    # and no function reads a definition as the default of an argument but those of the
    # closed cell, the tracer and the length of line
    defaults = {
        (name, parameter.name): parameter.default
        for name, function in public_callables().items()
        for parameter in inspect.signature(function).parameters.values()
        if isinstance(parameter.default, float)
    }
    assert defaults == {
        ("closed_cells", "least_um2"): oc.CELL_LEAST_UM2,
        ("closed_cells", "most_um2"): oc.CELL_MOST_UM2,
        ("alignment", "block_um"): 300.0,
        ("cut_for_length", "line_mm_per_mm2"): oc.LINE_MM_PER_MM2,
        ("continuity", "line_mm_per_mm2"): oc.LINE_MM_PER_MM2,
        ("trace", "cut"): oc.TRACER_CUT,
        ("trace", "least_um"): oc.TRACER_LEAST_UM,
    }
