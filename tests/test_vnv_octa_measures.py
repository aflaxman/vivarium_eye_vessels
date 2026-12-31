"""The measures of an OCTA picture: each reads what was built into a synthetic picture, they
are the measures that real exports were read with, and nothing in them can tell a real
picture from a rendered one.

A synthetic picture is built analytically (point values at pixel centres) from straight
bands with error-function edges (wide vessels), lines with Gaussian profiles
(capillaries), a flat background and noise, so that the answer of every measure is known.
The first part holds the 74 checks of the measures on such pictures. Their tolerances
allow for the stated biases of the readings, which are the same for real and rendered
pictures because both have the same grid of pixels:

- profiles are read with bilinear interpolation, which for lines at random phase to the
  grid acts like a triangle filter with an SD of one pixel / sqrt 6: a width w is expected
  at sqrt(w^2 + (2.355 um / sqrt 6)^2), a 10 to 90 % edge at 2.563 sqrt(s^2 + um^2 / 6);
- the brightness of a ridge is the mean grey of the pixels nearest to its centre line,
  which lie up to half a pixel beside it: a few per cent below the true peak;
- a skeleton on a grid of pixels is longer than the line it follows by up to 8 %.

After them: numbers of one synthetic scan that are held as they were when real exports
were measured (``REFERENCE_NUMBERS``); the detector of lines on planted lines; the wander
of the lines on planted walks; that no function is told what kind of picture it reads;
that no picture of a real data set is in
the repository; and the parts that go beyond one picture: the scan, the tolerance rule,
labels, the plateau against the width, the lumen under a rendering, and the bench.
"""

from __future__ import annotations

import ast
import functools
import hashlib
import inspect
import json
import re
import subprocess
from collections.abc import Callable, Iterator, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pytest
from octa_helpers import instrument_sources, roles, with_roles
from scipy import ndimage
from scipy.special import erf
from skimage.morphology import skeletonize

from vivarium_eye_vessels.retina import interchange
from vivarium_eye_vessels.vnv import octa_measures as om
from vivarium_eye_vessels.vnv import reference_data

REPOSITORY = Path(__file__).resolve().parent.parent
# The package as the repository holds it, which an installed copy is built from.
SOURCE = REPOSITORY / "src" / "vivarium_eye_vessels"
UM = 9.87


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
    ar, ac, br, bc = a[0], a[1], b[0], b[1]
    dr, dc = br - ar, bc - ac
    t = np.clip(((rr - ar) * dr + (cc - ac) * dc) / max(dr * dr + dc * dc, 1e-9), 0.0, 1.0)
    return np.hypot(rr - (ar + t * dr), cc - (ac + t * dc))


def band(
    shape: tuple[int, int],
    a: Sequence[float],
    b: Sequence[float],
    width_um: float,
    edge_sd_um: float,
    um: float = UM,
) -> np.ndarray:
    """A wide vessel: 1 inside, error-function edges (0 to 1)."""
    d = distance_to_segment(shape, a, b) * um
    s = np.sqrt(2.0) * edge_sd_um
    return 0.5 * (erf((d + width_um / 2) / s) - erf((d - width_um / 2) / s))


def line(
    shape: tuple[int, int],
    a: Sequence[float],
    b: Sequence[float],
    fwhm_um: float,
    um: float = UM,
) -> np.ndarray:
    """A capillary: a Gaussian profile of the given width at half height, peak 1."""
    d = distance_to_segment(shape, a, b) * um
    with np.errstate(under="ignore"):  # far from the line the profile is 0
        return np.exp(-0.5 * (d / (fwhm_um / 2.3548)) ** 2)


def capillary_field(
    shape: tuple[int, int],
    rng: np.random.Generator,
    count: int,
    fwhm_um: float,
    um: float = UM,
    hole: tuple[float, float, float] | None = None,
    least_px: float = 30.0,
) -> tuple[np.ndarray, list[tuple[np.ndarray, np.ndarray]]]:
    """Random straight lines (the largest of their profiles); none through the hole (row,
    column, radius in pixels)."""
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


def synthetic_scan(
    rng: np.random.Generator,
    um: float = UM,
    size: int = 304,
    plateau: float = 200.0,
    capillary_peak: float = 110.0,
    background: float = 30.0,
    capillary_fwhm: float = 22.0,
    edge_sd: float = 6.0,
    noise_cv: float = 0.0,
    hole_radius_um: float = 260.0,
    capillaries: int = 330,
) -> dict[str, Any]:
    """A picture like a 3 mm scan: two wide vessels of 80 and 55 um, capillaries, a zone."""
    shape = (size, size)
    hole = (size * 0.52, size * 0.47, hole_radius_um / um)
    wide = np.maximum(
        band(shape, (-20, 30), (size + 20, 120), 80.0, edge_sd, um),
        band(shape, (40, size + 20), (size - 20, size * 0.62), 55.0, edge_sd, um),
    )
    caps, lines = capillary_field(shape, rng, capillaries, capillary_fwhm, um, hole=hole)
    clean = background + np.maximum(
        (plateau - background) * wide, (capillary_peak - background) * caps
    )
    img = clean.copy()
    if noise_cv > 0:
        img = background + (clean - background) * rng.gamma(
            1.0 / noise_cv**2, noise_cv**2, shape
        )
    return {"img": img, "clean": clean, "hole": hole, "lines": lines, "wide": wide}


def grating(
    shape: tuple[int, int],
    spacing_um: float,
    fwhm_um: float,
    peak: float,
    background: float,
    angle_deg: float = 28.0,
    um: float = UM,
) -> np.ndarray:
    """Parallel lines (the largest of Gaussian profiles) with two wide vessels for the
    plateau."""
    rr, cc = np.indices(shape, dtype=float)
    a = np.radians(angle_deg)
    across = (rr * np.cos(a) - cc * np.sin(a)) * um
    nearest = np.abs((across + spacing_um / 2) % spacing_um - spacing_um / 2)
    lines = np.exp(-0.5 * (nearest / (fwhm_um / 2.3548)) ** 2)
    wide = np.maximum(
        band(shape, (-20, 30), (shape[0] + 20, 120), 80.0, 6.0, um),
        band(shape, (40, shape[1] + 20), (shape[0] - 20, shape[1] * 0.62), 55.0, 6.0, um),
    )
    return background + np.maximum((200.0 - background) * wide, (peak - background) * lines)


def plant_bright(
    img: np.ndarray, rows: Sequence[int], d: float, v: float, rng: np.random.Generator
) -> np.ndarray:
    """Bulk motion in a B-scan: every value of a row rises towards the plateau by the share
    d, with a texture."""
    out = img.astype(float).copy()
    for row in rows:
        texture = rng.gamma(1 / 0.35**2, 0.35**2, img.shape[1])
        out[row] = out[row] + np.clip(d * texture, 0, 1) * np.maximum(v - out[row], 0.0)
    return out


def plant_break(img: np.ndarray, row: int, shift_px: int) -> np.ndarray:
    """A displaced scan: all rows from one on shifted along the row."""
    out = img.copy()
    out[row:] = np.roll(img[row:], shift_px, axis=1)
    return out


def eight_bit(img: np.ndarray) -> np.ndarray:
    """A picture as a file holds it: whole grey levels from 0 to 255."""
    return np.round(np.clip(img, 0, 255))


# ----------------------------------------------------------------------------
# the 74 checks on pictures whose answer is known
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


def checks_of_the_skeleton_length() -> list[Check]:
    checks = []
    for angle in (0.0, 20.0, 45.0, 70.0):
        dr, dc = 100 * np.sin(np.radians(angle)), 100 * np.cos(np.radians(angle))
        mask = (
            distance_to_segment((300, 300), (150 - dr, 150 - dc), (150 + dr, 150 + dc)) <= 2.0
        )
        length = om.line_length_px(skeletonize(mask))
        checks.append(
            Check(
                f"skeleton length of a straight bar 200 px long at {angle:.0f} deg",
                length,
                200.0,
                17.0,
                "px",
            )
        )
    rr, cc = np.indices((300, 300))
    ring = np.abs(np.hypot(rr - 150, cc - 150) - 80.0) <= 2.0
    checks.append(
        Check(
            "skeleton length of a circle of radius 80 px",
            om.line_length_px(skeletonize(ring)),
            2 * np.pi * 80,
            0.08 * 2 * np.pi * 80,
            "px",
        )
    )
    return checks


def checks_of_the_traced_pieces() -> list[Check]:
    mask = distance_to_segment((200, 200), (20, 20), (180, 150)) <= 1.5
    mask |= distance_to_segment((200, 200), (100, 85), (30, 180)) <= 1.5  # a side branch
    paths = om.trace_paths(skeletonize(mask), least=5)
    longest = max(paths, key=len)
    steps = np.abs(np.diff(longest, axis=0)).max(axis=1)
    return [
        Check("pieces of a skeleton with one junction", len(paths), 3, 0),
        Check(
            "largest step between consecutive pixels of a traced piece",
            float(steps.max()),
            1.0,
            0.0,
            "px",
        ),
    ]


def checks_of_plateau_and_wide_vessels() -> list[Check]:
    checks = []
    rng = np.random.default_rng(1)
    scan = synthetic_scan(rng, noise_cv=0.10)
    img = scan["img"] + rng.normal(0, 4.0, scan["img"].shape)
    valid = np.ones(img.shape, dtype=bool)
    wide = om.wide_vessels(img, UM, valid)
    checks.append(
        Check(
            "plateau V of wide vessels (built 200, capillaries at 110, gamma noise CV 0.10)",
            wide["V"],
            200.0,
            6.0,
            "grey",
        )
    )
    m = om.wide_vessel_measures(img, UM, valid, wide)
    blur = UM / np.sqrt(6.0)
    checks += [
        Check(
            "10 to 90 % edge width of wide vessels (edge SD 6 um, with the stated "
            "interpolation blur)",
            m["wide_edge_10_90_um"],
            2.563 * np.hypot(6.0, blur),
            2.5,
            "um",
        ),
        Check("plateau from the mean profiles", m["wide_plateau"], 200.0, 6.0, "grey"),
        # two vessels, 80 and 55 um; the median over the pieces lies between them
        Check(
            "width at half height of the narrowest wide pieces (55 um vessel)",
            m["wide_fwhm_p10_um"],
            55.0,
            4.0,
            "um",
        ),
        Check(
            "grain along wide vessels: CV (gamma noise 0.10 on a plateau of 200 over "
            "background 30, plus normal noise 4)",
            m["wide_grain_cv"],
            np.hypot(0.10 * 170 / 200, 4.0 / 200),
            0.02,
        ),
        Check(
            "grain along wide vessels: autocorrelation at 1 px (white noise)",
            m["wide_grain_r1"],
            0.0,
            0.15,
        ),
    ]
    # a sharper and a softer edge must come out apart
    for sd in (3.0, 10.0):
        scan = synthetic_scan(np.random.default_rng(2), edge_sd=sd)
        wide = om.wide_vessels(scan["img"], UM, valid)
        m = om.wide_vessel_measures(scan["img"], UM, valid, wide)
        checks.append(
            Check(
                f"10 to 90 % edge width, edge SD {sd:g} um, no noise",
                m["wide_edge_10_90_um"],
                2.563 * np.hypot(sd, blur),
                2.0,
                "um",
            )
        )
    # Correlated grain along the vessel: the estimator works on pieces of 24 pixels with a
    # straight line taken off, which removes slow variation; its expectation for this noise is
    # taken from the same estimator on straight vertical runs of 24 pixels through the field.
    scan = synthetic_scan(np.random.default_rng(3))
    field = ndimage.gaussian_filter(
        np.random.default_rng(4).normal(0, 1, scan["img"].shape), 1.5
    )
    field /= field.std()
    img = scan["img"] * (1 + 0.08 * field)
    wide = om.wide_vessels(img, UM, valid)
    m = om.wide_vessel_measures(img, UM, valid, wide)
    runs = [
        om.series_grain(200.0 * (1 + 0.08 * field[r : r + 24, c]))
        for r in range(0, 280, 24)
        for c in range(0, 304, 7)
    ]
    checks += [
        Check(
            "grain along wide vessels: autocorrelation at 1 px, noise smoothed with SD 1.5 "
            "px (expectation: same estimator on straight runs)",
            m["wide_grain_r1"],
            float(np.median([g["r1"] for g in runs])),
            0.12,
        ),
        Check(
            "grain along wide vessels: CV, multiplicative 0.08 smoothed (expectation: same "
            "estimator on straight runs)",
            m["wide_grain_cv"],
            float(np.median([g["cv"] for g in runs])),
            0.015,
        ),
    ]
    # the estimator itself on a long series
    rng = np.random.default_rng(6)
    z = rng.normal(0, 1, 20000)
    for i in range(1, len(z)):
        z[i] = 0.6 * z[i - 1] + 0.8 * z[i]
    g = om.series_grain(100.0 + 7.0 * z)
    checks += [
        Check("series: CV of a long AR(1) series (SD 7 on 100)", g["cv"], 0.07, 0.004),
        Check("series: autocorrelation at 1 sample (0.6)", g["r1"], 0.6, 0.02),
        Check("series: autocorrelation at 2 samples (0.36)", g["r2"], 0.36, 0.03),
    ]
    return checks


def checks_of_mask_zone_and_density() -> list[Check]:
    rng = np.random.default_rng(5)
    scan = synthetic_scan(rng, noise_cv=0.08)
    img = scan["img"]
    valid = np.ones(img.shape, dtype=bool)
    out = om.measure_picture(img, UM, valid)
    zone = out["_aux"]["zone"]
    checks = [
        Check("zone centre, row", zone["row"], scan["hole"][0], 6.0, "px"),
        Check("zone centre, column", zone["col"], scan["hole"][1], 6.0, "px"),
        # capillaries stay outside the hole with their centre lines; the mask reaches 6 um in
        Check(
            "inscribed radius of the zone (hole of 260 um for centre lines)",
            out["zone_inscribed_radius_um"],
            260.0,
            25.0,
            "um",
        ),
        Check("zone background mean / V (built 30 / 200)", out["zone_mean_rel"], 0.15, 0.01),
        Check("zone share of black pixels", out["zone_black_share"], 0.0, 0.0),
    ]
    # stripes: density, skeleton length, gap distance
    size = 300
    cc = np.indices((size, size))[1]
    period_px, on_px = 10, 4
    stripes = np.where((cc % period_px) < on_px, 200.0, 0.0)
    valid = np.ones((size, size), dtype=bool)
    mask = om.vessel_mask(stripes, valid, 200.0)
    d = om.density_measures(mask, UM, valid, None)
    built = float(
        np.mean(ndimage.gaussian_filter(stripes, om.MASK_SMOOTH_PX) > om.MASK_LEVEL * 200.0)
    )
    gap_px = period_px - round(built * period_px)
    centres = np.abs(np.arange(gap_px) - (gap_px - 1) / 2.0)
    expected_gap = np.mean((gap_px - 1) / 2.0 - centres + 1.0) * UM
    checks += [
        Check(
            "area density of stripes 4 px wide every 10 px (after the rule's smoothing)",
            d["density"],
            built,
            0.005,
        ),
        Check(
            "skeleton length per area of lines every 10 px",
            d["skeleton_mm_per_mm2"],
            1.0 / (period_px * UM * 1e-3),
            0.04 / (period_px * UM * 1e-3),
            "mm/mm2",
        ),
        Check(
            "mean distance of background pixels to the nearest vessel (gaps between stripes)",
            d["gap_distance_mean_um"],
            expected_gap,
            1.0,
            "um",
        ),
    ]
    # zone area on a clean mask with a disc-shaped hole
    rr, cc = np.indices((304, 304))
    mesh = ((rr % 6 == 0) | (cc % 6 == 0)) & (np.hypot(rr - 150, cc - 160) > 28.0)
    z = om.avascular_zone(mesh, UM, np.ones(mesh.shape, dtype=bool))
    disc_mm2 = np.pi * (28 * UM) ** 2 * 1e-6
    checks.append(
        Check(
            "zone area of a round hole of 28 px radius in a mesh with 6 px cells",
            z["area_mm2"],
            disc_mm2,
            0.12 * disc_mm2,
            "mm2",
        )
    )
    # a gap in the ring narrower than the disc does not let the zone out
    ring = np.abs(np.hypot(rr - 150, cc - 160) - 30.0) <= 1.5
    ring[150 - 2 : 150 + 3, 160:] = False  # a gap of 5 px = 49 um
    mesh2 = ring | (((rr % 30 == 0) | (cc % 30 == 0)) & (np.hypot(rr - 150, cc - 160) > 30.0))
    z2 = om.avascular_zone(mesh2, UM, np.ones(mesh.shape, dtype=bool))
    inside_mm2 = np.pi * (28.5 * UM) ** 2 * 1e-6
    checks.append(
        Check(
            "zone area behind a ring with a gap of 49 um (must stay the disc inside the ring)",
            z2["area_mm2"],
            inside_mm2,
            0.12 * inside_mm2,
            "mm2",
        )
    )
    return checks


def checks_of_thin_vessels() -> list[Check]:
    checks = []
    valid = np.ones((304, 304), dtype=bool)
    blur = 2.3548 * UM / np.sqrt(6.0)
    for fwhm, peak in ((22.0, 110.0), (30.0, 140.0), (16.0, 90.0)):
        rng = np.random.default_rng(int(fwhm))
        scan = synthetic_scan(rng, capillary_fwhm=fwhm, capillary_peak=peak, capillaries=90)
        out = om.measure_picture(scan["img"], UM, valid)
        sd_px = fwhm / 2.3548 / UM
        beside = float(np.mean(np.exp(-0.5 * (np.linspace(-0.5, 0.5, 201) / sd_px) ** 2)))
        checks += [
            Check(
                f"ridge brightness / V, lines of peak {peak:g} on 30, FWHM {fwhm:g} um (true "
                f"{peak / 200:.3f}; pixels up to 0.5 px beside the line)",
                out["ridge_brightness_rel"],
                (30 + (peak - 30) * beside) / 200.0,
                0.03,
            ),
            Check(
                f"ridge width at half height, FWHM {fwhm:g} um (with the stated "
                "interpolation blur)",
                out["ridge_fwhm_um"],
                np.hypot(fwhm, blur),
                2.5,
                "um",
            ),
            Check(
                f"width between steepest points, FWHM {fwhm:g} um (Gaussian: 2 SD, with blur)",
                out["ridge_derivative_um"],
                2.0 * np.hypot(fwhm, blur) / 2.3548,
                4.0,
                "um",
            ),
        ]
    # contrast with the gap: parallel lines, where the gap between two lines is known
    for spacing, fwhm, peak in ((70.0, 22.0, 110.0), (40.0, 22.0, 110.0), (40.0, 22.0, 70.0)):
        img = grating((304, 304), spacing, fwhm, peak, 30.0)
        out = om.measure_picture(img, UM, valid)
        sd = fwhm / 2.3548
        sd_read = np.hypot(sd, UM / np.sqrt(6.0))  # the profile as it is read
        top = 30.0 + (peak - 30.0) * sd / sd_read
        if spacing < 50:
            gap = 30.0 + (peak - 30.0) * (sd / sd_read) * 2.0 * np.exp(
                -0.5 * (spacing / 2 / sd_read) ** 2
            )
        else:
            gap = 30.0 + (peak - 30.0) * (sd / sd_read) * np.exp(
                -0.5 * (min(spacing / 2, 60.0) / sd_read) ** 2
            )
        gap = min(gap, 30.0 + (peak - 30.0) * np.exp(-0.5 * (spacing / 2 / sd) ** 2) * 1.6)
        checks.append(
            Check(
                f"ridge contrast (peak - gap) / peak: lines of {peak:g} on 30 every "
                f"{spacing:g} um, FWHM {fwhm:g} um",
                out["ridge_contrast"],
                (top - gap) / top,
                0.07,
            )
        )
        # the dim grating (contrast 0.13 V at 40 um) is at the limit of the ridge rule
        if peak >= 110.0:
            checks.append(
                Check(
                    f"ridge length per area of lines every {spacing:g} um (1000 / spacing; "
                    "a skeleton is up to 8 % long)",
                    out["ridge_mm_per_mm2"],
                    1000.0 / spacing,
                    0.15 * 1000.0 / spacing,
                    "mm/mm2",
                )
            )
    # the reading of Mo et al. (enlarged picture, peak and trough of the derivative)
    line_px = np.zeros((64, 64), dtype=np.float32)
    line_px[:, 32] = 200.0
    fine = om.upsample_bicubic(line_px)
    t = np.arange(-4.0, 4.0 + 1e-6, 1.0 / om.MO_FACTOR)
    centre_row = np.array([(40 + 0.5) * om.MO_FACTOR - 0.5])
    centre_col = np.array([(32 + 0.5) * om.MO_FACTOR - 0.5])
    cross = om.sample_profiles(
        fine, centre_row, centre_col, np.array([0.0]), np.array([1.0]), t * om.MO_FACTOR
    )[0]
    checks.append(
        Check(
            "the rule of Mo et al. on a line one pixel wide in a bicubic enlargement (peak "
            "and trough of the kernel: 10/9 pixel)",
            om.steepest_width(cross, t, reach=3.0),
            10.0 / 9.0,
            0.08,
            "px",
        )
    )
    for fwhm in (30.0, 45.0):
        scan = synthetic_scan(
            np.random.default_rng(int(fwhm) + 1),
            capillary_fwhm=fwhm,
            capillary_peak=120.0,
            capillaries=70,
        )
        out = om.measure_picture(scan["img"], UM, valid)
        checks.append(
            Check(
                f"the rule of Mo et al. on lines of FWHM {fwhm:g} um (Gaussian: 2 SD = "
                f"{2 * fwhm / 2.3548:.1f} um; the enlargement does not blur)",
                out["ridge_mo_width_um"],
                2.0 * fwhm / 2.3548,
                2.5,
                "um",
            )
        )
    # beading: white multiplicative noise and a slow modulation along the lines
    rng = np.random.default_rng(11)
    scan = synthetic_scan(rng, capillaries=90)
    noisy = 30 + (scan["clean"] - 30) * rng.gamma(1 / 0.15**2, 0.15**2, scan["clean"].shape)
    out = om.measure_picture(noisy, UM, valid)
    checks += [
        Check(
            "beading: CV along ridges, gamma noise CV 0.15 on (110 - 30) over 30",
            out["ridge_beading_cv"],
            0.15 * 80 / 110,
            0.035,
        ),
        Check(
            "beading: autocorrelation at 1 px, white noise", out["ridge_beading_r1"], 0.0, 0.2
        ),
    ]
    rr, cc = np.indices(scan["clean"].shape)
    wave = 1.0 + 0.3 * np.sin(2 * np.pi * (rr + cc) / 12.0)
    out = om.measure_picture(30 + (scan["clean"] - 30) * wave, UM, valid)
    bound = 0.5 * 0.3 / np.sqrt(2) * 80 / 110
    checks += [
        Check(
            "beading: CV along ridges under a 30 % modulation (upper bound 0.3 / sqrt 2 x "
            "80 / 110; lines at all angles to the wave)",
            out["ridge_beading_cv"],
            bound,
            bound,
        ),
        Check(
            "beading: autocorrelation at 1 px under a slow modulation (positive)",
            float(out["ridge_beading_r1"] > 0.3),
            1.0,
            0.0,
        ),
    ]
    return checks


def checks_of_the_texture() -> list[Check]:
    rng = np.random.default_rng(21)
    size = 300
    z = rng.normal(0, 1, (size, size))
    for i in range(1, size):
        z[:, i] = 0.6 * z[:, i - 1] + np.sqrt(1 - 0.36) * z[:, i]
    region = np.ones((size, size), dtype=bool)
    a = om.autocorrelation(100 + 10 * z, region)
    checks = [
        Check("autocorrelation along rows at 1 px, AR(1) with 0.6", a["x1"], 0.6, 0.03),
        Check("autocorrelation along rows at 2 px", a["x2"], 0.36, 0.03),
        Check("autocorrelation along columns at 1 px", a["y1"], 0.0, 0.03),
    ]
    rr, cc = np.indices((size, size))
    disc = np.hypot(rr - 150, cc - 150) < 14
    a = om.autocorrelation(100 + 10 * z, disc)
    checks.append(
        Check("the same inside a disc of 14 px radius (as in a zone)", a["x1"], 0.6, 0.12)
    )
    smooth = ndimage.gaussian_filter(rng.normal(0, 1, (size, size)), 0.8, mode="wrap")
    a = om.autocorrelation(smooth, region)
    checks.append(
        Check(
            "autocorrelation at 1 px of white noise smoothed with SD 0.8 px (exp(-1 / (4 x "
            "0.64)))",
            a["x1"],
            np.exp(-1 / (4 * 0.64)),
            0.03,
        )
    )
    # spectrum
    um = 10.0
    f0 = 17.0  # cycles per mm
    wave = 100 + 50 * np.sin(2 * np.pi * f0 * cc * um * 1e-3)
    s = om.power_spectrum(wave, um, region)
    checks += [
        Check(
            "share of the power of a 17 cycles/mm wave in the ring 15 to 20",
            s["band_15_20"],
            1.0,
            0.03,
        ),
        Check(
            "spectral centroid of that wave", s["centroid_cyc_per_mm"], f0, 0.5, "cycles/mm"
        ),
    ]
    white = rng.normal(100, 10, (size, size))
    s = om.power_spectrum(white, um, region)
    checks.append(
        Check(
            "white noise: power at high frequency across rows over along rows",
            s["rows_over_columns_high"],
            1.0,
            0.1,
        )
    )
    lined = white + rng.normal(0, 6, size)[:, None]
    s = om.power_spectrum(lined, um, region)
    v = om.line_variance_share(lined, region)
    checks += [
        Check(
            "white noise SD 10 plus an offset per row of SD 6: that ratio ((12.5 + 18) / 12.5)",
            s["rows_over_columns_high"],
            2.44,
            0.45,
        ),
        Check(
            "share of variance in whole rows: pixel noise SD 10, row offsets SD 6 (the "
            "running median of 9 takes a little off)",
            v["rows_variance_share"],
            36.0 / 136.0,
            0.07,
        ),
        Check(
            "share of variance in whole columns of the same picture",
            v["cols_variance_share"],
            (100.0 / 300.0) / 136.0,
            0.004,
        ),
    ]
    return checks


def checks_of_two_slabs() -> list[Check]:
    checks = []
    rng = np.random.default_rng(31)
    scan = synthetic_scan(rng)
    sup = scan["img"]
    valid = np.ones(sup.shape, dtype=bool)
    res = om.measure_picture(sup, UM, valid)
    wide, zone = res["_aux"]["wide"], res["_aux"]["zone"]
    own, _ = capillary_field(
        sup.shape, np.random.default_rng(32), 300, 22.0, hole=scan["hole"]
    )
    distance = ndimage.distance_transform_edt(~wide["mask"]) * UM
    beside = (distance >= 40.0) & (distance <= 100.0)
    own_contrast = sup[wide["core"]].mean() - sup[beside].mean()
    for share in (0.4, 0.0, -0.2):
        # Built in: a share of (plateau - background) = 170 grey. The measure divides by the
        # contrast of the vessel against what lies beside it in the superficial picture,
        # capillaries included, and sees the deep slab's own pattern under the vessels.
        deep = 40 + 90 * own + share * 170.0 * scan["wide"] + rng.normal(0, 3, sup.shape)
        r = om.slab_relation(sup, deep, UM, valid, wide, zone)
        built = (
            share
            * 170.0
            * (scan["wide"][wide["core"]].mean() - scan["wide"][beside].mean())
            / own_contrast
        )
        chance = (own[wide["core"]].mean() - own[beside].mean()) * 90.0 / own_contrast
        checks.append(
            Check(
                "copy of wide superficial vessels in the deep slab, built "
                f"{share:+.1f} of (plateau - background)",
                r["copy_of_wide_vessels"],
                built + chance,
                0.02,
            )
        )
    deep = 40 + 90 * own + rng.normal(0, 3, sup.shape)
    r = om.slab_relation(sup, deep, UM, valid, wide, zone)
    checks.append(
        Check(
            "correlation of two slabs with independent patterns", r["correlation"], 0.0, 0.06
        )
    )
    r = om.slab_relation(sup, 0.5 * sup + 10, UM, valid, wide, zone)
    checks.append(
        Check(
            "correlation of a slab with a scaled copy of itself", r["correlation"], 1.0, 1e-6
        )
    )
    return checks


def checks_of_the_lines() -> list[Check]:
    rng = np.random.default_rng(41)
    scan = synthetic_scan(rng, noise_cv=0.12)
    img = np.clip(scan["img"] + rng.normal(0, 5, scan["img"].shape), 0, 255)
    valid = np.ones(img.shape, dtype=bool)
    checks = [
        Check(
            "line events in a picture without lines (rows)",
            om.line_events(img, valid, 200.0, 0)["events"],
            0,
            0,
        ),
        Check(
            "line events in a picture without lines (columns)",
            om.line_events(img, valid, 200.0, 1)["events"],
            0,
            0,
        ),
    ]
    planted = plant_bright(img, [60, 150, 151, 240], 0.2, 200.0, rng)
    e = om.line_events(planted, valid, 200.0, 0)
    checks += [
        Check(
            "bright line events found of 3 planted (one of them two rows wide), share 0.2",
            e["bright"],
            3,
            0,
        ),
        Check(
            "they are found where they were planted",
            float(set(e["bright_lines"]) == {60, 150, 151, 240}),
            1.0,
            0.0,
        ),
        Check(
            "no event along columns in that picture",
            om.line_events(planted, valid, 200.0, 1)["events"],
            0,
            0,
        ),
    ]
    broken = plant_break(plant_break(img, 100, 4), 200, -3)
    e = om.line_events(broken, valid, 200.0, 0)
    checks.append(Check("breaks found of 2 planted (4 and 3 px)", e["breaks"], 2, 0))
    dark = img.copy()
    dark[80] *= 0.3
    e = om.line_events(dark, valid, 200.0, 0)
    checks.append(Check("dark line found of 1 planted", e["dark"], 1, 0))
    return checks


CHECKS: dict[str, Callable[[], list[Check]]] = {
    "skeleton length": checks_of_the_skeleton_length,
    "traced pieces": checks_of_the_traced_pieces,
    "plateau and wide vessels": checks_of_plateau_and_wide_vessels,
    "mask, zone and density": checks_of_mask_zone_and_density,
    "thin vessels": checks_of_thin_vessels,
    "texture": checks_of_the_texture,
    "two slabs": checks_of_two_slabs,
    "lines": checks_of_the_lines,
}


@functools.lru_cache(maxsize=None)
def checked(group: str) -> tuple[Check, ...]:
    """The checks of one group, made once for the session."""
    return tuple(CHECKS[group]())


@pytest.mark.parametrize("group", list(CHECKS))
def test_a_measure_reads_what_was_built_into_a_synthetic_picture(group: str) -> None:
    failed = [str(check) for check in checked(group) if not check.passes]
    assert not failed, "\n".join(failed)


def test_the_checks_on_synthetic_pictures_are_74() -> None:
    counts = {group: len(checked(group)) for group in CHECKS}
    assert sum(counts.values()) == 74, counts
    names = [check.name for group in CHECKS for check in checked(group)]
    assert len(set(names)) == len(names), "two checks have one name"


# ----------------------------------------------------------------------------
# one scan as files hold it, and the numbers that real exports were read with
# ----------------------------------------------------------------------------
ANGIOVUE_3MM_UM = 3000.0 / 304


def standard_noise(rng: np.random.Generator, shape: tuple[int, ...]) -> np.ndarray:
    """Noise of mean 0 and SD 1 made of uniform numbers alone, the sum of twelve less 6: of
    all that a generator draws, these are the least likely ever to be drawn otherwise."""
    return rng.random((12, *shape)).sum(axis=0) - 6.0


def reference_scan() -> dict[str, np.ndarray]:
    """A synthetic scan of an AngioVue at 3 mm in whole grey levels: a superficial picture
    with grain, two bright rows and a break, and a deep one that copies the wide vessels
    of the superficial picture at 0.3 of their plateau over the background."""
    rng = np.random.default_rng(2026)
    scan = synthetic_scan(rng)
    shape = scan["img"].shape
    sup = 30.0 + (scan["clean"] - 30.0) * (1.0 + 0.10 * standard_noise(rng, shape))
    sup += 3.0 * standard_noise(rng, shape)
    for row in (60, 61):  # raised towards the plateau by 0.3 of the way, with a texture
        share = np.clip(0.3 * (1.0 + 0.35 * standard_noise(rng, shape[1:])), 0.0, 1.0)
        sup[row] += share * np.maximum(200.0 - sup[row], 0.0)
    sup = plant_break(sup, 200, 3)
    own, _ = capillary_field(shape, np.random.default_rng(2027), 200, 22.0, hole=scan["hole"])
    deep = 40.0 + 90.0 * own + 0.3 * 170.0 * scan["wide"] + 3.0 * standard_noise(rng, shape)
    return {"superficial": eight_bit(sup), "deep": eight_bit(deep)}


@functools.lru_cache(maxsize=None)
def measured_reference_scan() -> dict[str, dict[str, Any]]:
    """The measurements of the reference scan, made once for the session."""
    pictures = reference_scan()
    valid = om.valid_mask("angiovue_3mm", pictures["superficial"].shape)
    return om.measure_scan(pictures, ANGIOVUE_3MM_UM, valid)


# What the measures gave for the reference scan when the real exports were read with them.
# A change of a definition, or of a library under one, moves these numbers, and with them
# every comparison of a rendered picture with a real one: the real pictures then have to be
# measured again.
REFERENCE_NUMBERS: dict[str, dict[str, float]] = {
    "superficial": {
        "V": 200.0,
        "zone_inscribed_radius_um": 269.3554749465036,
        "zone_area_mm2": 0.3558474722991689,
        "zone_mean_rel": 0.1499526627218935,
        "zone_sd_rel": 0.015440211334240436,
        "zone_skewness": 0.004294656319010452,
        "zone_acf_x1": -0.035616272454219645,
        "grey_p50_rel": 0.22,
        "grey_p99": 207.0,
        "grey_mean": 62.39307373472949,
        "grey_sd": 40.374795397908954,
        "acf_x1": 0.8656404605694261,
        "acf_y1": 0.8781495866674964,
        "spectrum_band_10_12.5": 0.0651220403814455,
        "spectrum_centroid_cyc_per_mm": 8.511394623623119,
        "spectrum_rows_over_columns_high": 1.2253005940220925,
        "rows_variance_share": 0.010167457308508697,
        "density": 0.3742801047120419,
        "skeleton_mm_per_mm2": 14.854086024568725,
        "gap_distance_mean_um": 32.14495321007734,
        "wide_fwhm_um": 75.61020762399104,
        "wide_edge_10_90_um": 19.114441413631567,
        "wide_plateau": 200.0987234524339,
        "wide_fwhm_p10_um": 51.124013192019504,
        "wide_base": 57.62512288007463,
        "wide_mo_minus_fwhm_um": 0.1509308389196491,
        "wide_grain_cv": 0.07926955563332252,
        "wide_grain_r1": -0.11694136251480292,
        "ridges": 492,
        "ridge_mm_per_mm2": 7.920416864045477,
        "ridge_brightness_rel": 0.5316145833333333,
        "ridge_brightness_p10_rel": 0.5108409090909092,
        "ridge_fwhm_um": 22.913279845337208,
        "ridge_derivative_um": 20.566143570761113,
        "ridge_contrast": 0.6096134984563988,
        "ridge_gap_rel": 0.20382065752074432,
        "ridge_mo_width_um": 19.56655503875625,
        "ridge_beading_cv": 0.07843090225285457,
        "ridge_beading_r1": -0.1554316967965218,
        "lines_rows_bright": 1,
        "lines_rows_breaks": 1,
        "lines_rows_excess_of_bright_rel": 0.1884950657894737,
    },
    "deep": {
        "V_own": 122.0,
        "zone_mean_rel": 0.20010650887573964,
        "zone_acf_y1": 0.09295851556950527,
        "density": 0.31886998254799304,
        "skeleton_mm_per_mm2": 10.232145395386558,
        "ridges": 206,
        "ridge_brightness_rel": 0.6281,
        "ridge_beading_cv": 0.039380948249152684,
        "pair_correlation": 0.2116392677852881,
        "pair_copy_of_wide_vessels": 0.30572706033175995,
        "pair_deep_on_wide": 104.22498979175174,
        "pair_deep_beside_wide": 61.76090398733266,
    },
}
# The reference scan itself, as SHA-256 of its grey levels: the numbers are held for this
# picture and for no other. Of the digests of pictures in the tests of the instrument
# this one, and those of one shot of every preset in the tests of the acquisition, are
# carried from machine to machine: the others compare two runs on one machine. The
# picture is made with filters in floating point and rounded to whole grey
# levels, so a numerical library that rounds a last digit otherwise can move a pixel by
# one level; with numpy held to three sets of processor instructions on one machine it
# stayed. Where it moves and neither the generator nor the way the picture is built has
# changed, the pictures of the two machines are compared first. A few pixels that differ
# by one grey level are that rounding: the digest is then no test for more than one
# machine, and the numbers below are held for the picture of each with the tolerance
# that those pixels need, not by a second digest.
REFERENCE_SCAN_SHA256 = {
    "superficial": "0316632ed71220f9b2c660cd11afcf816de5a020a878b5ce7546ff0713971bde",
    "deep": "1f86d31fadcbb169cc9bd0d13f22ac8038eb97b5ec072be99fd47153cd0237df",
}


@pytest.mark.parametrize("slab", ["superficial", "deep"])
def test_the_measures_are_the_ones_that_real_exports_were_read_with(slab: str) -> None:
    picture = reference_scan()[slab].astype(np.uint8)
    assert hashlib.sha256(picture.tobytes()).hexdigest() == REFERENCE_SCAN_SHA256[slab], (
        "The reference scan is not the picture that the held numbers were measured on: "
        "the generator draws other numbers, the picture is built otherwise, or a numerical "
        "library rounds a pixel to another grey level (see REFERENCE_SCAN_SHA256)."
    )
    measured = measured_reference_scan()[slab]
    held = REFERENCE_NUMBERS[slab]
    assert len(held) >= 10
    moved = {
        key: (measured.get(key), value)
        for key, value in held.items()
        if not np.isclose(measured.get(key, np.nan), value, rtol=1e-6, atol=1e-9)
    }
    assert not moved, f"measured against held: {moved}"


def test_every_number_of_a_scan_is_in_the_dictionary_and_the_reverse() -> None:
    scan = measured_reference_scan()
    given = set(scan["superficial"]) | set(scan["deep"])
    assert given - set(om.QUANTITIES) == set(), "numbers that the dictionary does not have"
    assert set(om.QUANTITIES) - given == set(), "entries of the dictionary that no slab has"
    for name, quantity in om.QUANTITIES.items():
        assert quantity.meaning and quantity.meaning == quantity.meaning.strip(), name
        assert quantity.unit == quantity.unit.strip(), name
    # the numbers are plain: a file can take them
    assert json.loads(json.dumps(scan))["deep"]["V"] == scan["deep"]["V"]
    # a rate is the count of something in a picture
    assert om.RATES <= set(om.QUANTITIES)
    for slab in scan.values():
        assert all(isinstance(slab[key], int) for key in om.RATES)
    assert all(om.QUANTITIES[key].unit == "per picture" for key in om.RATES)
    assert {
        key for key, quantity in om.QUANTITIES.items() if quantity.unit == "per picture"
    } == (om.RATES)


def test_a_deeper_slab_is_read_against_the_superficial_picture_of_its_scan() -> None:
    pictures = reference_scan()
    valid = om.valid_mask("angiovue_3mm", pictures["superficial"].shape)
    scan = measured_reference_scan()
    sup, deep = scan["superficial"], scan["deep"]

    # brightness is a share of the plateau of the superficial picture, in every slab
    assert deep["V"] == sup["V"] == sup["V_own"]
    assert deep["grey_p50_rel"] == deep["grey_p50"] / sup["V"]
    # the background is read in the zone of the superficial picture
    assert (
        deep["zone_pixels"] == sup["zone_pixels"]
        and deep["ring_pixels"] == sup["ring_pixels"]
    )
    # wide vessels are measured where they are the picture's own
    assert "wide_fwhm_um" in sup and not [key for key in deep if key.startswith("wide_f")]
    assert not [key for key in sup if key.startswith("pair_")]

    first = om.measure_picture(pictures["superficial"], ANGIOVUE_3MM_UM, valid)
    aux = first["_aux"]
    relation = om.slab_relation(
        pictures["superficial"],
        pictures["deep"],
        ANGIOVUE_3MM_UM,
        valid,
        aux["wide"],
        aux["zone"],
    )
    assert {key: deep[f"pair_{key}"] for key in relation} == relation
    # the copy of the wide vessels: "on" is their cores, "beside" 40 to 100 um from their outline
    on = aux["wide"]["core"] & valid
    outside = ndimage.distance_transform_edt(~aux["wide"]["mask"]) * ANGIOVUE_3MM_UM
    beside = (outside >= 40.0) & (outside <= 100.0) & valid
    above, below = pictures["superficial"], pictures["deep"]
    assert deep["pair_copy_pixels"] == on.sum() > 1000
    assert deep["pair_deep_on_wide"] == pytest.approx(below[on].mean())
    assert deep["pair_deep_beside_wide"] == pytest.approx(below[beside].mean())
    assert deep["pair_copy_of_wide_vessels"] == pytest.approx(
        (below[on].mean() - below[beside].mean()) / (above[on].mean() - above[beside].mean())
    )
    assert 0.2 < deep["pair_copy_of_wide_vessels"] < 0.4  # built in: a copy at 0.3
    assert abs(deep["pair_correlation"]) < 0.5

    # a slab measured alone is the slab of the scan; the reference is V and zone, nothing else
    alone = om.measure_scan({"superficial": pictures["superficial"]}, ANGIOVUE_3MM_UM, valid)
    assert_same_numbers(alone["superficial"], sup)
    reference = {"V": first["V"], "zone": aux["zone"], "real": True, "key": "a file name"}
    told_more = om.measure_picture(
        pictures["deep"], ANGIOVUE_3MM_UM, valid, reference=reference
    )
    assert_same_numbers(
        om.flat(told_more), {k: v for k, v in deep.items() if k[:5] != "pair_"}
    )


def assert_same_numbers(one: dict[str, Any], other: dict[str, Any]) -> None:
    """Two flat results hold the same numbers; a NaN is the same as a NaN."""
    assert set(one) == set(other)
    different = {
        key: (one[key], other[key])
        for key in one
        if not (one[key] == other[key] or (one[key] != one[key] and other[key] != other[key]))
    }
    assert not different


def test_the_ring_of_a_zone_is_the_pixels_between_one_and_two_inscribed_radii() -> None:
    rr, cc = np.indices((304, 304))
    mesh = ((rr % 6 == 0) | (cc % 6 == 0)) & (np.hypot(rr - 150, cc - 160) > 28.0)
    valid = np.ones(mesh.shape, dtype=bool)
    valid[150:, 200:] = False
    zone = om.avascular_zone(mesh, UM, valid)
    assert zone["ok"]

    ring = om.zone_ring(zone, UM, valid)

    radius = zone["inscribed_radius_um"] / UM
    from_centre = np.hypot(rr - zone["row"], cc - zone["col"])
    assert np.array_equal(ring, (from_centre >= radius) & (from_centre <= 2 * radius) & valid)
    assert ring.sum() == pytest.approx(
        3 * np.pi * radius**2 - (~valid & (from_centre <= 2 * radius)).sum(), rel=0.03
    )
    assert not (ring & zone["inner"]).any() and ring[150 - int(1.5 * radius), 160]

    # the share of black pixels of the ring, in a picture whose upper half is black between
    # the vessels
    picture = np.where(mesh, 200.0, np.where(rr < 150, 0.0, 20.0))
    levels = om.ring_levels(picture, ring)
    assert levels == {
        "ring_pixels": int(ring.sum()),
        "ring_black_share": float((picture[ring] == 0).mean()),
    }
    assert 0.3 < levels["ring_black_share"] < 0.6
    assert om.ring_levels(picture, ring & (rr == 150) & (cc < 120)) == {}  # fewer than 30

    # in a measured picture the ring is that of the zone of the picture, or of its reference
    dark = eight_bit(reference_scan()["superficial"] - 38.0)
    measured = om.measure_picture(dark, ANGIOVUE_3MM_UM)
    own_ring = om.zone_ring(
        measured["_aux"]["zone"], ANGIOVUE_3MM_UM, np.ones(dark.shape, bool)
    )
    assert measured["ring_pixels"] == own_ring.sum()
    assert measured["ring_black_share"] == (dark[own_ring] == 0).mean() > 0.1
    assert measured["ring_black_share"] < measured["zone_black_share"]


def test_cut_outs_are_measured_as_small_pictures_without_zone_and_wide_vessels() -> None:
    img = reference_scan()["superficial"]

    tiles = om.region_tiles(img, 150, 150)

    assert set(tiles) == {"fovea", "up", "down", "left", "right"}
    assert all(tile.shape == (91, 91) for tile in tiles.values())
    assert np.array_equal(tiles["fovea"], img[105:196, 105:196])
    # a cut-out beside the one on the zone shares a row or a column of pixels with it
    assert np.array_equal(tiles["up"][-1], tiles["fovea"][0])
    assert np.array_equal(tiles["down"][0], tiles["fovea"][-1])
    assert np.array_equal(tiles["left"][:, -1], tiles["fovea"][:, 0])
    assert np.array_equal(tiles["right"][:, 0], tiles["fovea"][:, -1])
    # a cut-out that would leave the picture is left out
    assert set(om.region_tiles(img, 150, 60)) == {"fovea", "up", "down", "right"}
    assert set(om.region_tiles(img, 20, 150)) == {"down"}
    assert om.region_tiles(img[:150], 20, 150) == {}

    regions = om.measure_regions(img, UM, 150, 150)
    assert set(regions) == set(tiles)
    for name, result in regions.items():
        smooth = ndimage.gaussian_filter(tiles[name].astype(float), 0.7)
        assert result["V"] == pytest.approx(np.percentile(smooth, 99.5))
        assert result["pixels"] == 91 and result["wide_core_pixels"] == 0
        assert np.isnan(result["V_own"])
        assert not [key for key in result if key.startswith(("zone_", "wide_f", "ring_"))]
        assert 0.0 < result["density"] < 1.0 and result["ridges"] > 0


# ----------------------------------------------------------------------------
# the detector of lines on planted lines
# ----------------------------------------------------------------------------
@pytest.mark.parametrize("seed", [101, 102, 103])
def test_the_line_detector_finds_planted_bright_lines_and_breaks(seed: int) -> None:
    rng = np.random.default_rng(seed)
    scan = synthetic_scan(rng, noise_cv=0.12)
    img = eight_bit(scan["img"] + rng.normal(0, 5, scan["img"].shape))
    valid = np.ones(img.shape, dtype=bool)
    v = om.wide_vessels(img, UM, valid)["V"]
    n = img.shape[0]

    # bright lines: rows raised towards the plateau by 0.4 of the way, with a texture
    rows = sorted(rng.choice(np.arange(10, n - 10, 12), size=4, replace=False).tolist())
    planted = eight_bit(plant_bright(img, rows, 0.4, v, rng))
    found = om.line_events(planted, valid, v, 0)
    assert set(rows) <= set(found["bright_lines"])
    assert found["bright"] >= 4 and found["excess_of_bright_rel"] > 0.03
    # the same lines as columns of the picture turned over
    assert om.line_events(planted.T, valid, v, 1)["bright_lines"] == found["bright_lines"]

    # breaks: all rows from one on displaced by two pixels; found between it and the row before
    breaks = rng.choice(np.arange(20, n - 20), size=10, replace=False).tolist()
    found_breaks = sum(
        (row - 1) in om.line_events(plant_break(img, row, 2), valid, v, 0)["break_lines"]
        for row in breaks
    )
    assert found_breaks >= 8, f"{found_breaks} of 10 breaks of 2 px"


def excess_of_rows(img: np.ndarray) -> np.ndarray:
    """For every row of a picture the mean over its pixels of (grey - median of the same
    pixel in the two rows before and the two after): the rule of the detector, a second
    time. NaN for the two rows at either edge."""
    excess = np.full(img.shape[0], np.nan)
    for row in range(2, img.shape[0] - 2):
        beside = np.median(img[[row - 2, row - 1, row + 1, row + 2]], axis=0)
        excess[row] = float((img[row] - beside).mean())
    return excess


def test_a_line_is_an_event_from_five_robust_sds_where_those_are_more_than_0p03_v() -> None:
    """A row is a bright line when it is brighter than its neighbours by more than 5
    robust SDs of that excess over the picture and by more than 0.03 V. In a picture
    whose rows differ little the 0.03 V decide; here the rows differ much, as in a
    picture with offsets of its rows, and the 5 SDs decide: of two rows that are raised
    above their neighbours by the same amount at every pixel, the one at 4.5 SDs is no
    event and the one at 5.5 SDs is one."""
    rng = np.random.default_rng(77)
    size, v = 300, 100.0
    columns = 20.0 * np.sin(np.arange(size) / 7.0)
    offsets = rng.normal(0.0, 2.0, size)
    img = 100.0 + columns[None, :] + offsets[:, None] + rng.normal(0.0, 0.5, (size, size))
    valid = np.ones(img.shape, dtype=bool)
    assert om.line_events(img, valid, v, 0)["events"] == 0
    spread = om.robust_sd(excess_of_rows(img)[2:-2])

    def raised(row: int, amount: float) -> None:
        img[row] = np.median(img[[row - 2, row - 1, row + 1, row + 2]], axis=0) + amount

    raised(90, 4.5 * spread)
    raised(200, 5.5 * spread)
    excess = excess_of_rows(img)
    spread = om.robust_sd(excess[2:-2])
    found = om.line_events(img, valid, v, 0)

    # five robust SDs are three times the 0.03 V here, and four of them more as well
    assert 5.0 * spread > 4.0 * spread > 2.0 * 0.03 * v
    assert 4.3 < excess[90] / spread < 4.7 and 5.3 < excess[200] / spread < 5.7
    assert found["bright_lines"] == [200] and found["bright"] == 1 and found["dark"] == 0
    # and the mirror image: a row as far below its neighbours is a dark line
    raised(90, -5.5 * spread)
    raised(200, -4.5 * spread)
    spread = om.robust_sd(excess_of_rows(img)[2:-2])
    found = om.line_events(img, valid, v, 0)
    assert 5.3 < -excess_of_rows(img)[90] / spread < 5.7
    assert found["dark_lines"] == [90] and found["bright"] == 0
    # with a plateau so bright that 0.03 V are more than the five SDs, the 0.03 V decide
    assert 0.03 * 600.0 > 5.7 * spread
    assert om.line_events(img, valid, 600.0, 0)["events"] == 0


# ----------------------------------------------------------------------------
# the wander of the lines of a picture
# ----------------------------------------------------------------------------
def net_of_thin_vessels(seed: int, side: int = 240) -> np.ndarray:
    """A picture of thin vessels that bend and meet: bright lines on a dark ground where a
    smooth random field over the pixels passes through 0."""
    numbers = np.random.default_rng(seed).standard_normal((side, side))
    with np.errstate(under="ignore"):
        field = ndimage.gaussian_filter(numbers, 4.0, mode="wrap")
        return 40.0 + 160.0 * np.exp(-((field / field.std() / 0.25) ** 2))


def with_a_walk(picture: np.ndarray, seed: int, step_px: float, axis: str) -> np.ndarray:
    """A picture whose rows were each read a little aside of the row before: by a random
    walk with steps of so many pixels, root mean square, along the rows or across them."""
    rows, columns = np.indices(picture.shape, dtype=float)
    steps = np.random.default_rng(seed).standard_normal(len(picture))
    walk = np.cumsum(step_px * steps / np.sqrt((steps**2).mean()))
    aside = (walk - walk.mean())[:, None]
    places = [rows, columns + aside] if axis == "along_px" else [rows + aside, columns]
    return ndimage.map_coordinates(picture, places, order=3, mode="nearest")


def wander_of(pictures: Sequence[np.ndarray]) -> dict[str, np.ndarray]:
    """The wander of the lines over some pictures: the root of the mean of its squares,
    each with the sign of its number."""
    read = [om.line_wander(picture) for picture in pictures]
    found = {}
    for axis in ("along_px", "across_px"):
        numbers = np.array([one[axis] for one in read])
        mean = (np.sign(numbers) * numbers**2).mean(axis=0)
        found[axis] = np.sign(mean) * np.sqrt(np.abs(mean))
    return found


@pytest.mark.parametrize(
    "axis, other", [("along_px", "across_px"), ("across_px", "along_px")]
)
def test_the_wander_of_the_lines_finds_the_walk_that_was_planted(
    axis: str, other: str
) -> None:
    """In four pictures of a net of bending vessels every row is read aside of the row
    before it by a walk of a known step. For rows next to each other the measure gives
    the step over sqrt(2) along the axis on which the walk was planted, up to a half more
    across the rows, and about half of it for a step of half the length. Along the other
    axis it gives next to nothing at any distance, as it does for the pictures as they were
    and for the columns of a picture whose rows wander. Across the rows the walk shows for
    rows further apart as well."""
    nets = [net_of_thin_vessels(seed) for seed in range(4)]
    still = wander_of(nets)
    for values in still.values():
        assert abs(values[0]) < 0.06 and values.max() < 0.08

    walking = {
        step: [with_a_walk(net, 60 + seed, step, axis) for seed, net in enumerate(nets)]
        for step in (0.1, 0.2)
    }
    found = {step: wander_of(pictures) for step, pictures in walking.items()}
    expected = 0.2 / np.sqrt(2.0)
    if axis == "along_px":
        assert found[0.2][axis][0] == pytest.approx(expected, rel=0.15)
    else:
        assert expected < found[0.2][axis][0] < 1.6 * expected
        assert (found[0.2][axis] > still[axis] + 0.1).all()
    assert found[0.1][axis][0] == pytest.approx(0.5 * found[0.2][axis][0], rel=0.2)
    for step in (0.1, 0.2):
        of_columns = wander_of([picture.T for picture in walking[step]])
        for values in (found[step][other], *of_columns.values()):
            assert abs(values[0]) < 0.06 and values.max() < 0.08


def test_the_wander_of_the_lines_is_what_the_parts_of_a_row_have_in_common() -> None:
    """The rule a second time, row by row: the displacement of a row against the mean of
    its two neighbours k rows away, by a least-squares fit to the slopes of the picture in
    each part of the row without two pixels at either end; and of the displacements of all
    parts, each less its mean and held at three robust SDs, the root of the mean covariance
    of two parts, with its sign. A picture without anything in it has no wander."""
    picture = net_of_thin_vessels(9, 60)[:, :50]
    # a grain, so that every part of a row has slopes
    picture = picture + 8.0 * np.random.default_rng(10).random(picture.shape)
    rows, parts, width = 60, 3, 16
    down = ndimage.gaussian_filter1d(picture, 0.7, axis=0, order=1)
    for k in (1, 4):
        aside = np.zeros((parts, 2, rows - 2 * k))
        for row in range(k, rows - k):
            mean = 0.5 * (picture[row - k] + picture[row + k])
            slopes = np.column_stack([np.gradient(mean), down[row]])
            for part in range(parts):
                read = slice(part * width + 2, (part + 1) * width - 2)
                fitted = np.linalg.lstsq(
                    slopes[read], (mean - picture[row])[read], rcond=None
                )
                aside[part, :, row - k] = fitted[0]
        aside -= aside.mean(axis=2, keepdims=True)
        found = om.line_wander(picture, (k,), parts)
        for axis, name in enumerate(("along_px", "across_px")):
            of_parts = aside[:, axis]
            most = 4.44 * np.median(np.abs(of_parts))
            held = np.clip(of_parts, -most, most)
            pairs = [
                np.mean((held[a] - held[a].mean()) * (held[b] - held[b].mean()))
                for a in range(parts)
                for b in range(a)
            ]
            common = np.mean(pairs) * held.shape[1] / (held.shape[1] - 1)
            assert found[name].shape == (1,)
            assert found[name][0] == pytest.approx(
                np.sign(common) * np.sqrt(abs(common)), abs=1e-6
            )
    # the distances stand in the order in which they are asked
    several = om.line_wander(picture, (4, 1), parts)
    for name, numbers in om.line_wander(picture, (1, 4), parts).items():
        assert several[name].tolist() == numbers[::-1].tolist()
    nothing = om.line_wander(np.full((40, 40), 7.0))
    assert all(not numbers.any() and len(numbers) == 5 for numbers in nothing.values())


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
IMPORTED = {
    "__future__",
    "collections",
    "contextlib",
    "dataclasses",
    "functools",
    "math",
    "typing",
    "warnings",
    "numpy",
    "pandas",
    "PIL",
    "scipy",
    "skimage",
    "vivarium_eye_vessels",
}
# The loops that call a renderer leave numpy as their caller has set it.
CALL_A_RENDERER = {"vessel_tables", "su_channels", "yao_widening"}


def public_callables() -> dict[str, Callable[..., Any]]:
    """Every function of the module that others may call, and the methods of its classes."""
    found: dict[str, Callable[..., Any]] = {}
    for name, thing in vars(om).items():
        if name.startswith("_") or getattr(thing, "__module__", None) != om.__name__:
            continue
        if inspect.isfunction(thing):
            found[name] = thing
        elif inspect.isclass(thing):
            for method_name, method in vars(thing).items():
                if not inspect.isfunction(method):
                    continue
                if not method_name.startswith("_") or method_name == "__init__":
                    found[f"{name}.{method_name}"] = method
    return found


def test_no_function_is_told_whether_a_picture_is_real_or_rendered() -> None:
    callables = public_callables()
    assert len(callables) > 60 and "measure_picture" in callables
    for name, function in callables.items():
        parameters = inspect.signature(function).parameters
        assert not set(parameters) & SAYS_WHAT_A_PICTURE_IS, name
        for parameter in parameters.values():
            assert "Path" not in str(parameter.annotation), f"{name}({parameter.name})"

    # a picture, a pixel size, a mask and, for a deeper slab, the reference: nothing else
    def given(function: Callable[..., Any]) -> list[str]:
        return list(inspect.signature(function).parameters)

    assert given(om.measure_picture) == ["img", "um", "valid", "reference", "region_only"]
    assert given(om.measure_scan) == ["pictures", "um", "valid"]
    assert given(om.slab_relation) == ["sup", "deep", "um", "valid", "wide", "zone"]
    assert given(om.label_measures) == ["mask", "um", "lines", "valid"]
    assert given(om.wide_vessel_pieces) == ["img", "um", "valid"]
    assert given(om.line_wander) == ["img", "apart", "quarters"]


def test_the_module_opens_no_file_and_sees_no_name_of_one() -> None:
    tree = ast.parse(Path(om.__file__).read_text(encoding="utf-8"))
    imported, called = set(), set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            imported.add((node.module or "").split(".")[0])
        elif isinstance(node, ast.Call):
            function = node.func
            called.add(
                function.attr
                if isinstance(function, ast.Attribute)
                else getattr(function, "id", "")
            )
    assert imported <= IMPORTED, imported - IMPORTED
    assert not called & OPENS_A_FILE, called & OPENS_A_FILE
    # the checks see a call that opens a file where there is one
    assert "fromarray" in called and "skeletonize" in called


def test_the_mask_of_a_device_is_chosen_by_whoever_calls() -> None:
    named_by_device = [
        name
        for name, function in public_callables().items()
        if {"preset", "device"} & set(inspect.signature(function).parameters)
    ]
    assert named_by_device == ["valid_mask"]
    tree = ast.parse(Path(om.__file__).read_text(encoding="utf-8"))
    calls = [
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.Call) and getattr(node.func, "id", "") == "valid_mask"
    ]
    assert not calls, "a measure chooses a mask by itself"

    # the icon of the slab in the export of an AngioVue at 3 mm, with four pixels round it
    valid = om.valid_mask("angiovue_3mm", (304, 304))
    assert not valid[273:297, 7:22].any() and (~valid).sum() == 32 * 23
    assert (
        not valid[269:301, 3:26].any() and valid[268, 3:26].all() and valid[269:301, 26].all()
    )
    # at 6 mm: from the first row of the icon to the lower edge, six pixels beside it
    valid = om.valid_mask("angiovue_6mm_hd", (400, 400))
    assert not valid[358:390, 10:30].any() and (~valid).sum() == 42 * 32
    assert not valid[358:400, 4:36].any() and valid[357].all() and valid[:, 36].all()
    # a picture of another size, and a device without an icon, are valid everywhere
    assert om.valid_mask("angiovue_3mm", (400, 400)).all()
    for name in om.WITHOUT_ICON:
        assert om.valid_mask(name, (300, 300)).all()
    of_plex = ("plex_3mm", "plex_6mm", "plex_3mm_matched", "plex_3mm_export")
    assert om.WITHOUT_ICON == ("triton_3mm", "triton_6mm", *of_plex)
    # a device that is none of the presets is said to be none, and is valid everywhere
    nobody_knows = om.valid_mask(None, (64, 80))
    assert nobody_knows.shape == (64, 80) and nobody_knows.all()
    # A name that the module does not know is refused: the device of a preset, a name
    # that is misspelt and a name of one's own would otherwise pass for a device
    # without an icon, and the icon would stay in what is measured.
    for unknown in ("optovue_rtvue_xr", "Angiovue_3mm", "angiovue_3mm ", "angiovue", ""):
        with pytest.raises(ValueError, match="valid_mask does not know a preset") as refusal:
            om.valid_mask(unknown, (304, 304))
        assert repr(unknown) in str(refusal.value) and "'angiovue_3mm'" in str(refusal.value)
    # the device is named in text: anything else would pass for a device without an icon
    for no_name in (3, ("angiovue_3mm",), b"angiovue_3mm", True):
        with pytest.raises(ValueError, match="takes the name of a preset as text"):
            om.valid_mask(no_name, (304, 304))


REFUSED_AT_THE_DOORS: dict[str, tuple[Callable[[], Any], str]] = {
    "no picture": (
        lambda: om.measure_picture(None, 10.0),
        "A picture is a 2-D array of numbers.*got a value of the type NoneType",
    ),
    "text for a picture": (
        lambda: om.measure_picture("scan.png", 10.0),
        "A picture is a 2-D array of numbers.*type str",
    ),
    "a picture in colours": (
        lambda: om.measure_picture(np.zeros((32, 32, 3)), 10.0),
        r"A picture is a 2-D array of numbers.*shape \(32, 32, 3\)",
    ),
    "a picture without pixels": (
        lambda: om.measure_picture(np.zeros((0, 32)), 10.0),
        r"A picture is a 2-D array of numbers.*shape \(0, 32\)",
    ),
    "pixels of no size": (
        lambda: om.measure_picture(np.zeros((32, 32)), 0.0),
        r"size of a pixel \(um\) is a number of micrometres above 0; got 0.0",
    ),
    "pixels of a size below 0": (
        lambda: om.measure_scan({"superficial": np.zeros((32, 32))}, -10.0),
        r"size of a pixel \(um\).*got -10.0",
    ),
    "a size of a pixel as text": (
        lambda: om.measure_picture(np.zeros((32, 32)), "9.87"),
        r"size of a pixel \(um\).*got '9.87'",
    ),
    "a size of a pixel that is no number": (
        lambda: om.measure_picture(np.zeros((32, 32)), float("nan")),
        r"size of a pixel \(um\).*got nan",
    ),
    "a mask of another shape": (
        lambda: om.measure_picture(np.zeros((32, 32)), 10.0, np.ones((32, 31), dtype=bool)),
        r"mask of a picture \(valid\) has the shape of the picture, \(32, 32\); got \(32, 31\)",
    ),
    "a scan without its superficial picture": (
        lambda: om.measure_scan({"deep": np.zeros((32, 32))}, 10.0),
        r"with the slab 'superficial'.*got \['deep'\]",
    ),
    "a scan that is no dict": (
        lambda: om.measure_scan(np.zeros((32, 32)), 10.0),
        "pictures of a scan are a dict of pictures.*got ndarray",
    ),
    "slabs of two shapes": (
        lambda: om.measure_scan(
            {"superficial": np.zeros((32, 32)), "deep": np.zeros((32, 30))}, 10.0
        ),
        r"have one shape; the superficial picture has \(32, 32\) and .* 'deep' \(32, 30\)",
    ),
    "a superficial picture in colours": (
        lambda: om.measure_scan({"superficial": np.zeros((32, 32, 3))}, 10.0),
        "The superficial picture is a 2-D array of numbers",
    ),
    "lines of no picture": (
        lambda: om.line_wander(np.zeros((32, 32, 3))),
        r"A picture is a 2-D array of numbers.*shape \(32, 32, 3\)",
    ),
    "lines at no distance": (
        lambda: om.line_wander(np.zeros((32, 32)), ()),
        r"\(apart\): one whole number or more, each from 1 to 15 in a picture of 32 rows",
    ),
    "lines at the distance 0": (
        lambda: om.line_wander(np.zeros((32, 32)), (1, 0)),
        r"\(apart\): one whole number or more.*got \(1, 0\)",
    ),
    "lines at a distance that is a fraction": (
        lambda: om.line_wander(np.zeros((32, 32)), (1.0,)),
        r"\(apart\): one whole number or more.*got \(1.0,\)",
    ),
    "one distance where a list is asked": (
        lambda: om.line_wander(np.zeros((32, 32)), 2),
        r"\(apart\): one whole number or more.*got 2",
    ),
    "lines further apart than the picture has room for": (
        lambda: om.line_wander(np.zeros((32, 32)), (16,)),
        r"\(apart\): one whole number or more, each from 1 to 15",
    ),
    "one part of a row": (
        lambda: om.line_wander(np.zeros((32, 32)), quarters=1),
        r"\(quarters\) are a whole number from 2 up.*got 1 for rows of 32 pixels",
    ),
    "parts of a row of seven pixels": (
        lambda: om.line_wander(np.zeros((32, 31)), quarters=4),
        r"\(quarters\) are a whole number from 2 up, of at least eight pixels each; got 4",
    ),
    "a label in three dimensions": (
        lambda: om.label_measures(np.zeros((8, 8, 2), dtype=bool), 10.0),
        "A label is a 2-D array of numbers",
    ),
    "a label on pixels of no size": (
        lambda: om.label_measures(np.zeros((8, 8), dtype=bool), 0.0),
        r"size of a pixel \(um\)",
    ),
    "a label under a mask of another shape": (
        lambda: om.label_measures(np.zeros((8, 8), dtype=bool), 10.0, valid=np.ones((4, 4))),
        r"mask of a picture \(valid\)",
    ),
    "a phantom without a vessel": (
        lambda: om.parallel_vessels([], 3.0, 10.0),
        r"lumens of the vessels of a phantom \(lumens_um\) are one length or more.*got \[\]",
    ),
    "a lumen below 0": (
        lambda: om.parallel_vessels([20.0, -5.0], 3.0, 10.0),
        r"lumens of the vessels of a phantom \(lumens_um\).*got \[20.0, -5.0\]",
    ),
    "a lumen of nothing": (
        lambda: om.parallel_vessels([0.0], 3.0, 10.0),
        r"lumens of the vessels of a phantom \(lumens_um\)",
    ),
    "one lumen where a list is asked": (
        lambda: om.parallel_vessels(20.0, 3.0, 10.0),
        r"lumens of the vessels of a phantom \(lumens_um\).*got 20.0",
    ),
    "a field without a side": (
        lambda: om.parallel_vessels([20.0], 0.0, 10.0),
        r"side of a field \(field_mm\) is a length in mm above 0; got 0.0",
    ),
    "a side as text": (
        lambda: om.empty_field("3"),
        r"side of a field \(field_mm\).*got '3'",
    ),
    "an empty field of a side below 0": (
        lambda: om.empty_field(-3.0),
        r"side of a field \(field_mm\).*got -3.0",
    ),
    "speeds for another number of vessels": (
        lambda: om.parallel_vessels([20.0, 30.0], 3.0, 10.0, speeds=[1.0]),
        r"speeds of the vessels \(speeds\) are as many as the lumens \(2\).*got \[1.0\]",
    ),
    "a speed below 0": (
        lambda: om.parallel_vessels([20.0], 3.0, 10.0, speeds=[-0.1]),
        r"speeds of the vessels \(speeds\).*got \[-0.1\]",
    ),
    "vessels no distance apart": (
        lambda: om.parallel_vessels([20.0, 30.0], 3.0, 10.0, spacing_um=0.0),
        r"spacing of the vessels \(spacing_um\) is a length above 0; got 0.0",
    ),
    "a reading that is none": (
        lambda: om.vessel_tables(lambda *given: {}, [6.5], 3.0, readings=("x",)),
        r"readings of a picture are one or more of \['picture', 'linear', 'enlarged'\]",
    ),
    "no reading": (
        lambda: om.vessel_tables(lambda *given: {}, [6.5], 3.0, readings=()),
        "readings of a picture are one or more of",
    ),
    "tables of no vessel": (
        lambda: om.vessel_tables(lambda *given: {}, [], 3.0),
        r"lumens of the vessels of a phantom \(lumens_um\)",
    ),
    "channels at no sampling step": (
        lambda: om.su_channels(lambda *given: {}, steps_um=()),
        r"one sampling step or more \(steps_um\)",
    ),
    "channels of no width": (
        lambda: om.su_channels(lambda *given: {}, widths_um=[]),
        r"one width or more \(widths_um\)",
    ),
    "a target that is no spread": (
        lambda: om.near(0.5, {"n": 30, "median": 0.5}),
        "target of a comparison is the spread of the real pictures of a set",
    ),
    "a number for a target": (
        lambda: om.near(0.5, 0.5),
        "target of a comparison is the spread",
    ),
}


@pytest.mark.parametrize("case", list(REFUSED_AT_THE_DOORS))
def test_what_the_measures_cannot_read_is_refused_by_the_name_of_the_argument(
    case: str,
) -> None:
    """A picture, a scan, a label and a phantom are checked where they come in, and what
    cannot be read is a ``ValueError`` that says which argument it is: not an error from
    inside numpy or scipy, and not a number of something that cannot be."""
    call, said = REFUSED_AT_THE_DOORS[case]

    with pytest.raises(ValueError, match=said):
        call()


def test_what_the_doors_let_in_is_read_as_before() -> None:
    """The checks change nothing for what can be read: a mask of 0 and 1 is a mask, a
    picture may be held as a list of rows, and the size of a pixel may be a whole number
    or a number of numpy."""
    pictures = reference_scan()
    valid = om.valid_mask("angiovue_3mm", pictures["superficial"].shape)
    as_floats = measured_reference_scan()

    with_numbers = om.measure_scan(
        pictures, np.float64(ANGIOVUE_3MM_UM), valid.astype(np.uint8)
    )
    for slab in pictures:
        assert_same_numbers(with_numbers[slab], as_floats[slab])
    small = np.add.outer(np.arange(48.0), np.arange(48.0))
    as_rows = om.measure_picture(small.tolist(), 10, region_only=True)
    as_array = om.measure_picture(small, 10.0, region_only=True)
    assert_same_numbers(om.flat(as_rows), om.flat(as_array))
    # a label and its mask, as lists
    label = om.label_measures([[0, 1, 0], [0, 1, 0], [0, 1, 0]], 10.0, valid=np.ones((3, 3)))
    assert label["fraction"] == pytest.approx(1 / 3)
    # a phantom of one vessel, with its lumen as a number of numpy and its speeds as a tuple
    nodes, segments, _, places = om.parallel_vessels(
        (np.float64(20.0),), np.float32(1.0), 10.0, speeds=(0.3,), spacing_um=np.int64(200)
    )
    assert len(places) == 1 and set(segments["speed"]) == {0.3}


def test_a_picture_gives_the_same_numbers_whatever_kind_of_array_holds_it() -> None:
    pictures = reference_scan()
    valid = om.valid_mask("angiovue_3mm", pictures["superficial"].shape)
    as_floats = measured_reference_scan()

    for kind in (np.uint8, np.float32, np.int64):
        held = {slab: picture.astype(kind) for slab, picture in pictures.items()}
        measured = om.measure_scan(held, ANGIOVUE_3MM_UM, valid)
        for slab in pictures:
            assert_same_numbers(measured[slab], as_floats[slab])
    # and the arrays that were handed over are as they were
    again = reference_scan()
    assert all(np.array_equal(pictures[slab], again[slab]) for slab in pictures)


def test_the_measures_do_not_depend_on_how_numpy_reports_errors() -> None:
    """Vivarium makes numpy raise where it would otherwise warn and carry on with a NaN.
    The measures mean the NaN: a picture without anything in it has no spectrum."""
    flat_picture = np.full((120, 120), 7.0)
    everything = np.ones(flat_picture.shape, dtype=bool)
    with pytest.raises(FloatingPointError):
        om.power_spectrum.__wrapped__(flat_picture, 10.0, everything)

    def measured() -> list[dict[str, Any]]:
        pictures = reference_scan()
        valid = om.valid_mask("angiovue_3mm", pictures["superficial"].shape)
        results = list(om.measure_scan(pictures, ANGIOVUE_3MM_UM, valid).values())
        for nothing in (flat_picture, np.zeros((120, 120)), np.full((96, 96), 255.0)):
            scan = om.measure_scan({"superficial": nothing, "deep": nothing}, 10.0)
            results += [scan["superficial"], scan["deep"]]
        return results

    strict = measured()
    with np.errstate(all="warn"):
        ordinary = measured()
    for one, other in zip(strict, ordinary, strict=True):
        assert_same_numbers(one, other)
    assert np.isnan(strict[2]["spectrum_centroid_cyc_per_mm"])

    # every function that computes sets the error state for itself
    left_alone = {
        name
        for name, function in public_callables().items()
        if not hasattr(function, "__wrapped__")
    }
    assert left_alone == CALL_A_RENDERER | {
        "Quantity.__init__",
        "BenchTarget.__init__",
        "BenchTarget.near",
    }


# ----------------------------------------------------------------------------
# no picture of a real data set is in the repository
# ----------------------------------------------------------------------------
PICTURE_SUFFIXES = (".png", ".jpg", ".jpeg", ".tif", ".tiff", ".bmp", ".gif", ".npy", ".npz")
# What a file of the repository may be without being named below: a Python source, or a
# document that is read as text.
SOURCES_AND_DOCUMENTS = (".py", ".md", ".rst")
# Every other file of the repository, with what it holds and where it is from. A file
# that is not named here fails the test, whatever its kind: a picture, a table, an
# archive, numbers as text. Nobody adds one without saying what is in it, and numbers
# of a real picture are not added at all.
FILES_OF_THE_REPOSITORY = {
    ".github/CODEOWNERS": "who reviews a change; names of maintainers, no data",
    ".github/workflows/build.yml": "the workflow that runs lint, tests and a simulation",
    ".github/workflows/update_readme.yml": "the workflow that renews the Python versions",
    ".gitignore": "what git leaves out, the archives of restricted data sets among it",
    ".zenodo.json": "the description of the package for an archive; a form, no data",
    "CODEOWNERS": "who reviews a change; names of maintainers, no data",
    "LICENSE": "the licence of the package, as text",
    "MANIFEST.in": "which files a source distribution takes; patterns, no data",
    "artifact_requirements.txt": "names of packages for an environment; no data",
    "docs/octa/scans.png": (
        "figure of the README: scans of four simulated eyes (seeds 508 to 511) as octa_dataset "
        "writes them with its defaults, both slabs; no real picture"
    ),
    "docs/vnv/contact_sheet.json": (
        "what vnv_contact_sheet drew: seeds, frames and the parameters of the observation "
        "model; written by the package, no measurement of a real picture"
    ),
    "docs/vnv/contact_sheet.png": (
        "figure of vnv_contact_sheet: four simulated eyes drawn as an expert labels a fundus "
        "photograph, above the expert vessel masks of four photographs of the HRF database "
        "(Budai et al. 2013; public, free for research), reduced"
    ),
    "docs/vnv/contact_sheet_av.png": (
        "the same figure with arteries and veins; those of the real eyes by the labels of "
        "Hemelings et al. 2019 (public)"
    ),
    "docs/vnv/growth.gif": (
        "animation of vnv_growth_gif: the development of one simulated eye; no real picture"
    ),
    "environment.sh": "a script that makes a development environment; no data",
    "pyproject.toml": "how the package is built and formatted; settings, no data",
    "python_versions.json": "the three versions of Python that the package supports",
    "requirements.txt": "one line that installs the package for development; no data",
    "sim_outputs_to_numpy_array.ipynb": (
        "a notebook that turns a simulated eye into a voxel array; code and text, saved "
        "without the output of any cell"
    ),
    "src/vivarium_eye_vessels/model_specifications/model_spec.yaml": (
        "the shipped model: the configuration of a simulation; no data"
    ),
    "src/vivarium_eye_vessels/octa/presets_noncommercial_notice.txt": (
        "the notice that three presets of the OCTA instrument carry, in the words of "
        "presets.NOTICE; text, no data"
    ),
    "src/vivarium_eye_vessels/vnv/data/hrf_anatomy_reference.json": (
        "48 anatomical measurements of each of the 15 healthy eyes of the HRF database "
        "(Budai et al. 2013; public), made by vnv/anatomy.py on its expert labels; numbers "
        "of fundus photographs, none of an OCTA picture"
    ),
    "src/vivarium_eye_vessels/vnv/data/hrf_frames.json": (
        "the field of view and the fitted labeller of each HRF photograph (Budai et al. "
        "2013; public): a few numbers a frame, no pixel of a picture"
    ),
    "src/vivarium_eye_vessels/vnv/data/hrf_structure_reference.json": (
        "31 image statistics of the expert vessel masks of the 15 healthy HRF eyes (Budai "
        "et al. 2013; public), made by vnv/structure.py; no pixel of a picture"
    ),
    "tests/reference/checksums.json": (
        "the SHA-256 sums of the 62 files of the reference of the capillary beds, which "
        "lie in the data directory and not here: names and sums, no data"
    ),
    "tests/reference/layer_params.json": (
        "the 79 parameters of the layer model with which the reference networks of the "
        "capillary beds were made: numbers of the model, none of a picture"
    ),
    "tests/reference/params.json": (
        "the 455 parameters of the capillary beds with which their reference networks "
        "were made: numbers of the model, none of a picture"
    ),
}
MOST_NUMBERS_OF_AN_ARRAY = 64
LONGEST_TEXT_WITHOUT_A_BLANK = 512
A_NUMBER = r"[-+]?(\d+\.?\d*|\.\d+)([eE][-+]?\d+)?"


def files_by_git(tree: Path) -> list[Path] | None:
    """What git tracks or would take up below a directory; None where git does not
    answer for it, as in a tree that was unpacked from an archive."""
    try:
        listed = subprocess.run(
            [
                "git",
                "-C",
                str(tree),
                "ls-files",
                "-z",
                "--cached",
                "--others",
                "--exclude-standard",
            ],
            capture_output=True,
            check=True,
            timeout=120,
        ).stdout
    except (OSError, subprocess.SubprocessError):
        return None
    paths = [tree / name for name in listed.decode().split("\0") if name]
    return sorted(path for path in paths if path.is_file())


def files_of(tree: Path) -> list[Path]:
    """The files of a checkout: what git tracks or would take up, where git answers for the
    tree; every file below it but git's own where it does not."""
    by_git = files_by_git(tree)
    if by_git is not None:
        return by_git
    paths = [path for path in tree.rglob("*") if ".git" not in path.relative_to(tree).parts]
    return sorted(path for path in paths if path.is_file())


def unnamed_files(files: Sequence[Path], tree: Path, every_kind: bool) -> list[str]:
    """The files of a tree that the list of this test does not name and has to: every
    file that is no Python source and no document (``every_kind``), or the picture files
    alone, by their suffixes."""
    found = []
    for path in files:
        suffix = path.suffix.lower()
        asked = (
            suffix not in SOURCES_AND_DOCUMENTS if every_kind else suffix in PICTURE_SUFFIXES
        )
        name = path.relative_to(tree).as_posix()
        if asked and name not in FILES_OF_THE_REPOSITORY:
            found.append(name)
    return sorted(found)


def digest(path: Path) -> str:
    """SHA-256 of the content of a file."""
    sha = hashlib.sha256()
    with path.open("rb") as file:
        for block in iter(lambda: file.read(1 << 20), b""):
            sha.update(block)
    return sha.hexdigest()


def copies_of_cached_files(
    tree: Sequence[Path], cached: Sequence[Path]
) -> list[tuple[Path, Path]]:
    """The files of a tree that are a file of the cache, byte for byte, each with that file.
    Only files of one size can be the same, so little is read; an empty file is no copy."""
    by_size: dict[int, list[Path]] = {}
    for path in tree:
        size = path.stat().st_size
        if size:
            by_size.setdefault(size, []).append(path)
    copies = []
    for original in cached:
        candidates = by_size.get(original.stat().st_size, [])
        if candidates:
            wanted = digest(original)
            copies += [(path, original) for path in candidates if digest(path) == wanted]
    return copies


def numbers_in_text(text: str) -> int:
    """How many numbers a text holds if it holds nothing but numbers, as a table that is
    read from a string does; 0 for any other text."""
    tokens = [token for token in re.split(r"[\s,;()\[\]]+", text) if token]
    return len(tokens) if tokens and all(re.fullmatch(A_NUMBER, t) for t in tokens) else 0


def is_number(node: ast.AST) -> bool:
    """Whether a piece of a source writes one number: a literal, with or without a sign, or
    nan or inf by name."""
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
        return is_number(node.operand)
    if isinstance(node, ast.Constant):
        return isinstance(node.value, (int, float, complex)) and not isinstance(
            node.value, bool
        )
    name = node.attr if isinstance(node, ast.Attribute) else getattr(node, "id", "")
    return name.lower() in ("nan", "inf")


def numbers_of(node: ast.AST) -> int:
    """How many numbers an array that is written out in a source holds; 0 for what is no
    array.

    An array is a list, tuple or set of numbers or of arrays, or a table whose keys and
    values are numbers or arrays. Bytes are an array of their length, and a text that
    holds nothing but numbers is one of as many. A record that names its values, a row
    with a name in it and a call are no arrays: what is written in them is looked at piece
    by piece.
    """
    if is_number(node):
        return 1
    if isinstance(node, ast.Constant):
        if isinstance(node.value, bytes):
            return len(node.value)
        return numbers_in_text(node.value) if isinstance(node.value, str) else 0
    if isinstance(node, (ast.List, ast.Tuple, ast.Set)):
        parts: list[ast.expr | None] = list(node.elts)
    elif isinstance(node, ast.Dict):
        parts = [*node.keys, *node.values]
    else:
        return 0
    counts = [0 if part is None else numbers_of(part) for part in parts]
    return sum(counts) if counts and all(counts) else 0


def large_literals(source: str) -> list[tuple[int, str]]:
    """The line and the kind of everything written out in a Python source that could hold
    a picture or a profile of one: an array of more than 64 numbers, or a text of more
    than 512 characters without a blank, which is how encoded data looks."""
    found = []

    def visit(node: ast.AST) -> None:
        count = numbers_of(node)
        if count > MOST_NUMBERS_OF_AN_ARRAY:
            found.append((node.lineno, f"{count} numbers"))
            return
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            longest = max((len(word) for word in node.value.split()), default=0)
            if longest > LONGEST_TEXT_WITHOUT_A_BLANK:
                found.append((node.lineno, f"{longest} characters without a blank"))
        for child in ast.iter_child_nodes(node):
            visit(child)

    visit(ast.parse(source))
    return found


def test_no_file_of_a_cached_data_set_is_in_the_repository() -> None:
    cache = reference_data.get_cache_dir()
    cached = (
        sorted(path for path in cache.rglob("*") if path.is_file()) if cache.is_dir() else []
    )
    if not cached:
        pytest.skip(f"no data set is cached under {cache}")
    tree = [path for path in files_of(REPOSITORY) if cache not in path.parents]
    assert len(tree) > 50

    copies = copies_of_cached_files(tree, cached)

    assert not copies, (
        "files of the repository that are files of a cached data set: "
        f"{[path.relative_to(REPOSITORY).as_posix() for path, _ in copies]}"
    )


def test_every_file_that_is_no_source_and_no_document_is_named_with_what_it_holds() -> None:
    """A picture is not the only form in which numbers of a real picture could enter the
    repository: a histogram as JSON, profiles as a table, a patch as text would do as
    well, and a JSON file among the reference data would be shipped with the package. So
    every file that git tracks or would take up is a Python source, a document, or a
    file of the list, with a line that says what it holds. Where git does not answer for
    the tree, which is then no checkout, the picture files are asked for alone: what
    else lies in such a tree is what a build or a run of the tests left there."""
    by_git = files_by_git(REPOSITORY)
    files = files_of(REPOSITORY)

    unnamed = unnamed_files(files, REPOSITORY, every_kind=by_git is not None)

    assert not unnamed, (
        "files of the repository that are no Python source and no document, and that the "
        f"list of this test does not name: {unnamed}. Numbers of a real picture do not "
        "enter the repository in any form; any other file is named with what it holds "
        "and where it is from. What a run has left in the checkout belongs outside it, "
        "or among what git ignores."
    )
    assert all(len(line.split()) >= 5 for line in FILES_OF_THE_REPOSITORY.values())
    if by_git is not None:
        held = {path.relative_to(REPOSITORY).as_posix() for path in files}
        gone = sorted(set(FILES_OF_THE_REPOSITORY) - held)
        assert not gone, f"files that the list names and the repository does not hold: {gone}"
    # the data that the package ships are of the list, each with its source
    shipped = sorted(
        path.relative_to(REPOSITORY).as_posix()
        for path in SOURCE.rglob("*")
        if path.is_file() and path.suffix in (".json", ".yaml")
    )
    assert shipped and set(shipped) <= set(FILES_OF_THE_REPOSITORY)
    assert all("HRF" in FILES_OF_THE_REPOSITORY[name] for name in shipped if "/data/" in name)


def test_the_list_of_files_sees_data_in_any_form(tmp_path: Path) -> None:
    """What the list asks of a tree, on a tree that the test makes: numbers of a picture
    as JSON beside the reference data, as a table beside the tests and as text beside
    the documents are each found, and so are an archive, an array and a picture; a
    source and a document are not asked for."""
    tree = tmp_path / "tree"
    planted = [
        "src/vivarium_eye_vessels/vnv/data/angiovue_reference.json",
        "tests/angiovue_profiles.csv",
        "docs/angiovue_patch.txt",
        "docs/patches.npz",
        "docs/vnv/a_scan.png",
        "data/scans.tar.gz",
        "notes",
    ]
    known = ["python_versions.json", "docs/vnv/growth.gif", "LICENSE"]
    harmless = ["src/vivarium_eye_vessels/octa/more.py", "docs/model.md", "README.rst"]
    for name in (*planted, *known, *harmless):
        (tree / name).parent.mkdir(parents=True, exist_ok=True)
        (tree / name).write_text("0.1 0.2 0.3\n", encoding="utf-8")
    files = sorted(path for path in tree.rglob("*") if path.is_file())

    assert unnamed_files(files, tree, every_kind=True) == sorted(planted)
    # by the suffixes of pictures alone only two of them are seen
    assert unnamed_files(files, tree, every_kind=False) == [
        "docs/patches.npz",
        "docs/vnv/a_scan.png",
    ]
    # a tree that is no checkout has no answer from git
    assert files_by_git(tmp_path / "nowhere") is None


def test_no_source_of_the_instrument_holds_a_large_array_of_numbers() -> None:
    sources = instrument_sources()
    assert SOURCE / "vnv" / "octa_measures.py" in sources
    assert Path(__file__).resolve() in sources
    # the modules of the instrument itself, their tests and what the tests share are
    # among them
    assert SOURCE / "octa" / "__init__.py" in sources
    assert [path for path in sources if path.parent == SOURCE / "octa"][1:]
    assert [path for path in sources if path.name.startswith("test_octa_")]
    assert REPOSITORY / "tests" / "octa_helpers.py" in sources

    found = {
        path.relative_to(REPOSITORY).as_posix(): large
        for path in sources
        if (large := large_literals(path.read_text(encoding="utf-8")))
    }

    assert not found, (
        f"written out, and large enough to hold a picture or a profile of one: {found}. No "
        "array, histogram, profile or patch of a real picture is in the code or in a test."
    )

    # the instrument and its measures hold one file that is no Python source: the text of
    # the notice that three presets carry, which is held as a text of a source is. With
    # the sources above that is all of them
    texts = [SOURCE / "octa" / "presets_noncommercial_notice.txt"]
    not_read = [
        path.relative_to(REPOSITORY).as_posix()
        for path in files_of(REPOSITORY)
        if "__pycache__" not in path.parts
        and path not in sources
        and path not in texts
        and (
            SOURCE / "octa" in path.parents
            or (SOURCE / "vnv" in path.parents and path.name.startswith("octa_"))
        )
    ]
    assert not not_read, (
        f"files of the instrument that are no Python source: {not_read}. A data file there "
        "needs a check of its own that it holds no array of a real picture."
    )
    for path in texts:
        prose = path.read_text(encoding="utf-8")
        assert large_literals(f"TEXT = {prose!r}\n") == [], path.name
        # prose with a few numbers in it, those of years and of records, and no table
        tokens = re.split(r"[\s,;()\[\]]+", prose)
        numbers = [token for token in tokens if re.fullmatch(A_NUMBER, token)]
        assert len(tokens) > 30 and len(numbers) <= 16, path.name


def test_the_checks_tell_a_large_array_and_a_copied_file(tmp_path: Path) -> None:
    numbers = [str(number) for number in range(65)]
    assert large_literals(f"TABLE = [{', '.join(numbers)}]\n") == [(1, "65 numbers")]
    assert large_literals(f"TABLE = [{', '.join(numbers[:64])}]\n") == []
    pairs = ", ".join(f"[{number}, -{number}.5]" for number in range(33))
    assert large_literals(f"import numpy\n\nA = numpy.array([{pairs}])\n") == [
        (3, "66 numbers")
    ]
    table = ", ".join(f"{number}: {number}e-3" for number in range(33))
    assert large_literals(f"def f():\n    return {{{table}}}\n") == [(2, "66 numbers")]
    assert large_literals(f"DATA = {bytes(range(65))!r}\n") == [(1, "65 numbers")]
    assert large_literals(f"TEXT = '''{' '.join(numbers)}'''\n") == [(1, "65 numbers")]
    assert large_literals(f"TEXT = '{'QUJD' * 129}'\n") == [
        (1, "516 characters without a blank")
    ]
    # a number that is none is written by its name, and an array in a record is an array
    gaps = ", ".join(numbers[:63] + ["nan", "-np.inf"])
    assert large_literals(f"PATCH = (\n    {gaps},\n)\n") == [(1, "65 numbers")]
    assert large_literals(f"HELD = {{'profile': [{', '.join(numbers)}], 'um': 9.87}}\n") == [
        (1, "65 numbers")
    ]
    # what is no array: prose with numbers in it, names, truth values, numbers handed to a
    # call, a record that names its values, and the rows of a table that begin with a name
    prose = " ".join(f"row {number} holds {number}.5 um," for number in range(65))
    names = ", ".join(f"'key_{number}'" for number in range(200))
    calls = ", ".join(f"f({number}, {number})" for number in range(65))
    harmless = f"A = '{prose}'\nB = [{names}]\nC = [True] * 100\nD = {{'x': [{calls}]}}\n"
    assert large_literals(harmless) == []
    record = ", ".join(f"'parameter_{number}': {number}.5" for number in range(100))
    rows = ", ".join(f"('row_{number}', 0.3, 0.5, 0.7, 0.8, 0, 0)" for number in range(20))
    assert large_literals(f"PARAMS = {{{record}}}\nROWS = ({rows})\n") == []

    cache, tree = tmp_path / "cache", tmp_path / "tree"
    (cache / "a_set").mkdir(parents=True)
    (tree / "docs").mkdir(parents=True)
    scan = bytes(range(200)) * 3
    (cache / "a_set" / "scan.png").write_bytes(scan)
    (cache / "empty").write_bytes(b"")
    (tree / "docs" / "figure.png").write_bytes(scan)  # the scan under another name
    as_long_and_another_picture = scan[:-1] + b"x"
    (tree / "docs" / "other.png").write_bytes(as_long_and_another_picture)
    (tree / "nothing").write_bytes(b"")

    held = files_of(tree)
    assert [path.name for path in held] == ["figure.png", "other.png", "nothing"]
    cached = sorted(path for path in cache.rglob("*") if path.is_file())
    assert copies_of_cached_files(held, cached) == [
        (tree / "docs" / "figure.png", cache / "a_set" / "scan.png")
    ]


# ----------------------------------------------------------------------------
# the tolerance rule
# ----------------------------------------------------------------------------
def test_the_spread_of_a_set_is_its_median_and_its_quartile_range() -> None:
    values = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 100.0]

    assert om.spread(values + [float("nan")]) == {
        "n": 9,
        "centre": 5.0,
        "q25": 3.0,
        "q75": 7.0,
        "sd": pytest.approx(4.0 / 1.349),
        "min": 1.0,
        "max": 100.0,
    }
    # where the quartiles coincide the plain SD stands in, so that a set has a scale
    same = om.spread([2.0, 2.0, 2.0, 2.0, 7.0])
    assert same["q25"] == same["q75"] == 2.0 and same["sd"] == pytest.approx(2.0)
    # a rate: the mean, and the plain SD
    counts = [0, 0, 0, 1, 1, 2, 4]
    rate = om.spread(counts, rate=True)
    assert rate["centre"] == pytest.approx(8 / 7) and rate["sd"] == pytest.approx(
        np.std(counts)
    )
    assert om.spread(counts)["centre"] == 1.0
    assert om.spread([]) == {"n": 0} == om.spread([float("nan")])
    # the values of a quantity over the measured pictures of a set
    rows = [
        {"V": 180.0, "zone_ok": True},
        {"V": float("nan")},
        {"zone_ok": False},
        {"V": 200},
    ]
    assert om.picture_values(rows, "V").tolist() == [180.0, 200.0]
    assert om.picture_values(rows, "zone_ok").tolist() == [1.0, 0.0]
    assert om.picture_values(rows, "density").size == 0


def test_a_rendered_median_is_near_within_two_robust_sds_or_a_tenth_of_the_median() -> None:
    wide = {"n": 30, "centre": 0.5, "sd": 0.04}
    assert om.near(0.579, wide) and om.near(0.421, wide)
    assert not om.near(0.581, wide) and not om.near(0.419, wide)
    narrow = {"n": 30, "centre": 0.5, "sd": 0.01}  # two SDs are 0.02: the tenth decides
    assert om.near(0.549, narrow) and om.near(0.451, narrow)
    assert not om.near(0.551, narrow) and not om.near(0.449, narrow)
    about_zero = {"n": 30, "centre": 0.0, "sd": 0.05}
    assert om.near(-0.099, about_zero) and not om.near(0.101, about_zero)
    assert not om.near(float("nan"), wide) and not om.near(0.5, {"n": 0})

    assert om.distance(0.58, wide) == pytest.approx(2.0)
    assert om.distance(0.47, narrow) == pytest.approx(-1.2)  # an SD is at least 5 % of 0.5
    assert np.isnan(om.distance(float("nan"), wide)) and np.isnan(om.distance(0.5, {"n": 0}))

    # the rule in words: within two robust SDs, an SD being the quartile range / 1.349 and
    # at least 5 % of the median, or within 10 % of the median
    rng = np.random.default_rng(8)
    for _ in range(2000):
        sample = rng.normal(rng.uniform(-2, 2), rng.uniform(0.01, 1.0), 12)
        real = om.spread(sample)
        value = real["centre"] + rng.normal(0, 3) * real["sd"]
        q25, q75 = np.percentile(sample, [25, 75])
        sd = max((q75 - q25) / 1.349, 0.05 * abs(np.median(sample)))
        by_the_words = abs(value - np.median(sample)) <= max(
            2 * sd, 0.10 * abs(np.median(sample))
        )
        assert om.near(value, real) == by_the_words
        assert om.near(value, real) == (abs(om.distance(value, real)) <= 2.0)
    assert om.LEAST_EYES == 8


def test_a_rate_of_events_is_near_within_two_standard_errors_of_the_difference() -> None:
    real_counts = [0] * 20 + [1] * 12 + [2] * 4
    real = om.spread(real_counts, rate=True)
    rendered = [0] * 30 + [1] * 10 + [2] * 2

    got = om.rate_near(rendered, real)

    mean = 14 / 42
    error = np.sqrt(mean / 42 + np.var(real_counts) / 36)  # events as counts; the real SD
    assert got == {
        "mean": pytest.approx(mean),
        "pictures": 42,
        "standard_error": pytest.approx(error),
        "distance": pytest.approx((mean - 20 / 36) / error),
        "near": True,
    }
    assert -2.0 < got["distance"] < -1.0
    # two standard errors are the bound, on either side of the real rate: of 40 pictures,
    # 37 and 12 events are within them and 42 and 8 are not
    for events, distance, near in ((37, 1.94, True), (42, 2.49, False), (12, -1.78, True)):
        counts = [1] * events + [0] * (40 - events) if events <= 40 else [2, 2] + [1] * 38
        assert sum(counts) == events and len(counts) == 40
        found = om.rate_near(counts, real)
        by_hand = (events / 40 - 20 / 36) / np.sqrt(events / 40**2 + np.var(real_counts) / 36)
        assert (
            found["distance"] == pytest.approx(by_hand) == pytest.approx(distance, abs=0.01)
        )
        assert found["near"] is near, events
    fewer = om.rate_near([1] * 8 + [0] * 32, real)
    assert fewer["distance"] == pytest.approx(-2.65, abs=0.01) and fewer["near"] is False
    # five times the real rate is not near; no event in any picture still has an error
    assert not om.rate_near([3] * 40 + [2] * 2, real)["near"]
    none = om.rate_near([0] * 12, real)
    assert none["mean"] == 0.0
    assert none["standard_error"] == pytest.approx(
        np.sqrt(1 / 12**2 + np.var(real_counts) / 36)
    )
    assert (
        om.rate_near([], real)["near"] is False
        and om.rate_near([1, 2], {"n": 0})["near"] is False
    )


# ----------------------------------------------------------------------------
# labels
# ----------------------------------------------------------------------------
def test_a_label_is_measured_by_its_share_its_length_and_its_stroke() -> None:
    size, um = 200, 10.0
    rr, cc = np.indices((size, size))
    stripes = (cc % 10) < 5  # strokes 5 px wide every 10 px

    m = om.label_measures(stripes, um)

    assert m["fraction"] == 0.5
    # one centre line every 10 px of 10 um: 10 mm per mm2; a skeleton ends before the border
    assert m["length_mm_per_mm2"] == pytest.approx(10.0, rel=0.03)
    assert m["width_px"] == pytest.approx(5.0, rel=0.03)
    assert m["width_edt_px"] == 5.0

    # a label that is lines one pixel wide is its own centre line
    lines = (cc % 10) == 2
    m = om.label_measures(lines, um, lines=True)
    steps = 20 * (size - 1)
    assert m == {
        "fraction": 0.1,
        "length_mm_per_mm2": pytest.approx(steps * um / 1000 / (size * um / 1000) ** 2),
        "width_px": pytest.approx(20 * size / steps),
    }
    # the mask of a picture counts for the label and for the area
    valid = cc < 100
    assert om.label_measures(lines, um, lines=True, valid=valid)["fraction"] == 0.1
    assert om.label_measures(stripes & (rr < 50), um, valid=rr < 50)["fraction"] == 0.5
    assert om.label_measures(stripes & (rr < 50), um)["fraction"] == 0.125
    # nothing labelled: no length, no stroke
    empty = om.label_measures(np.zeros((size, size), bool), um)
    assert empty["fraction"] == 0.0 and empty["length_mm_per_mm2"] == 0.0
    assert np.isnan(empty["width_px"]) and "width_edt_px" not in empty


def test_a_line_is_as_long_as_its_steps() -> None:
    diagonal = np.eye(100, dtype=bool)
    assert om.line_length_px(diagonal) == pytest.approx(99 * np.sqrt(2.0))
    assert om.line_length_px(diagonal[::-1]) == pytest.approx(99 * np.sqrt(2.0))
    row = np.zeros((5, 40), dtype=bool)
    row[2, 3:33] = True
    assert om.line_length_px(row) == 29.0 == om.line_length_px(row.T)
    # two straight steps round a corner are not a diagonal step as well
    corner = np.zeros((4, 4), dtype=bool)
    corner[1, 1] = corner[1, 2] = corner[2, 2] = True
    assert om.line_length_px(corner) == 2.0
    assert om.line_length_px(np.zeros((6, 6), dtype=bool)) == 0.0
    single = np.zeros((6, 6), dtype=bool)
    single[3, 3] = True
    assert om.line_length_px(single) == 0.0


def test_the_labels_of_a_set_are_summed_up_by_median_and_quartiles() -> None:
    rows = [
        {"fraction": 0.1, "length_mm_per_mm2": 9.0, "width_px": 1.0},
        {"fraction": 0.2, "length_mm_per_mm2": 10.0, "width_px": float("nan")},
        {"fraction": 0.4, "length_mm_per_mm2": 14.0, "width_px": 3.0, "width_edt_px": 2.0},
    ]

    summary = om.label_summary(rows)

    assert summary["n"] == 3
    assert summary["fraction"] == {
        "median": 0.2,
        "q1": pytest.approx(0.15),
        "q3": pytest.approx(0.3),
        "min": 0.1,
        "max": 0.4,
    }
    assert summary["width_px"]["median"] == 2.0  # the NaN of one picture is left out
    assert summary["width_edt_px"]["min"] == summary["width_edt_px"]["max"] == 2.0
    assert om.label_summary([]) == {"n": 0}


def test_a_picture_is_read_on_and_off_its_label() -> None:
    rr, cc = np.indices((91, 91))
    label = (cc % 7) < 2  # 26 of 91 columns
    picture = np.where(label, 120.0, 40.0) + (rr % 2)  # every other row a level brighter

    read = om.grey_by_label(picture.astype(np.uint8), label)

    assert read == {
        "label_fraction": pytest.approx(26 / 91),
        "grey_on_label": pytest.approx(120.0 + 45 / 91),
        "grey_off_label": pytest.approx(40.0 + 45 / 91),
    }
    # a label as a file holds it, 0 and 255, is the same label
    assert om.grey_by_label(picture, np.where(label, 255, 0).astype(np.uint8)) == read
    # nothing labelled, or everything: one of the two means is of no pixel
    nothing = om.grey_by_label(picture, np.zeros(label.shape, dtype=bool))
    assert nothing["label_fraction"] == 0.0 and np.isnan(nothing["grey_on_label"])
    assert nothing["grey_off_label"] == pytest.approx(picture.mean())
    everything = om.grey_by_label(picture, np.ones(label.shape, dtype=bool))
    assert everything["label_fraction"] == 1.0 and np.isnan(everything["grey_off_label"])


# ----------------------------------------------------------------------------
# the plateau of wide vessels against their width
# ----------------------------------------------------------------------------
def test_the_plateau_against_the_width_is_read_over_the_pieces_of_a_set() -> None:
    size = 304
    shape = (size, size)
    widths = (45.0, 65.0, 85.0, 105.0)
    fall = 0.5  # grey per um of width: built in

    pieces, plateaus = [], []
    for seed in (0, 1):
        rng = np.random.default_rng(seed)
        img = np.full(shape, 30.0)
        for k, width in enumerate(widths):
            start = (-20, 45 + 70 * k + rng.uniform(-8, 8))
            end = (size + 20, 30 + 70 * k + rng.uniform(-8, 8))
            peak = 230.0 - fall * width
            img = np.maximum(img, 30 + (peak - 30) * band(shape, start, end, width, 6.0))
        img = eight_bit(img + rng.normal(0, 3, shape))
        valid = np.ones(shape, dtype=bool)
        of_this = om.wide_vessel_pieces(img, UM, valid)
        plateaus.append(om.wide_vessels(img, UM, valid)["V"])
        pieces += of_this
        # a piece is a width, a plateau over V and a place in mm from the centre
        width_um, plateau, place = (np.array(v) for v in zip(*of_this))
        assert len(of_this) > 60 and set(np.round(width_um / 20.0)) == {2.0, 3.0, 4.0, 5.0}
        assert 0.9 < plateau.min() and plateau.max() < 1.2
        assert 0.0 < place.min() and place.max() < 0.5 * size * UM * np.sqrt(2.0) / 1000.0

    slope = om.width_slope(pieces)

    assert slope["pieces"] == len(pieces)
    assert slope["slope_per_10um"] == pytest.approx(-10 * fall / np.mean(plateaus), rel=0.1)
    assert 0.0 < slope["se"] < 0.1 * abs(slope["slope_per_10um"])
    assert 45.0 < slope["median_width_um"] < 105.0
    # the same pieces give the same error: its resampling has a seed of its own
    assert om.width_slope(pieces) == slope
    assert om.width_slope(pieces[:29]) is None
    assert om.wide_vessel_pieces(np.full(shape, 30.0), UM, np.ones(shape, dtype=bool)) == []


# ----------------------------------------------------------------------------
# in the rendered eye: the lumen under a place of the picture
# ----------------------------------------------------------------------------
def crossing_vessels() -> tuple[pd.DataFrame, pd.DataFrame]:
    """A hand-made network, mm: a capillary along y = 0 (A), a vein along x = 0.2 that
    crosses it (B), a capillary of the deep bed along y = 0.5 (C), and a capillary as wide
    as A along x = -0.7, later in the table (D)."""
    x = [-1.0, -0.5, 0.0, 0.5, 1.0, 0.2, 0.2, 0.2, -1.0, 1.0, -0.7, -0.7]
    y = [0.0, 0.0, 0.0, 0.0, 0.0, -1.0, 0.0, 1.0, 0.5, 0.5, -1.0, 1.0]
    nodes = pd.DataFrame({"x": x, "y": y, "depth": 0.05})
    segments = pd.DataFrame(
        {
            "a": [0, 1, 2, 3, 5, 6, 8, 10],
            "b": [1, 2, 3, 4, 6, 7, 9, 11],
            "radius": [0.003] * 4 + [0.020] * 2 + [0.003, 0.003],
            "kind": [3] * 4 + [2] * 2 + [3, 3],
            "bed": [1] * 4 + [1] * 2 + [3, 2],
            "speed": [0.5] * 4 + [2.0] * 2 + [float("nan"), 9.0],
        }
    )
    return nodes, segments


def test_the_vessel_under_a_place_is_the_widest_within_reach() -> None:
    nodes, segments = crossing_vessels()
    lookup = om.LumenLookup(nodes, segments)

    on_a = lookup.under(-0.4, 0.0)
    assert on_a == {"lumen_um": 6.0, "kind": 3, "bed": 1, "speed": 0.5}
    # a thin vessel is found within 8 um of its axis, a wide one within its radius
    assert lookup.under(-0.4, 0.0079) == on_a and lookup.under(-0.4, -0.0081) is None
    assert lookup.under(0.2 + 0.0199, 0.6)["lumen_um"] == 40.0
    assert lookup.under(0.2 + 0.0201, 0.6) is None
    # beyond the end of a vessel the distance is that to its end
    assert lookup.under(1.005, 0.0) == on_a and lookup.under(1.0081, 0.0) is None
    # where two vessels cross the wider one is under the place
    assert lookup.under(0.2, 0.0) == {"lumen_um": 40.0, "kind": 2, "bed": 1, "speed": 2.0}
    # of two equally wide vessels the first of the table
    assert lookup.under(-0.7, 0.0) == on_a
    assert om.LumenLookup(nodes, segments.iloc[::-1]).under(-0.7, 0.0)["speed"] == 9.0
    # a vessel without a speed has none; a place over nothing has no vessel
    deep = lookup.under(0.6, 0.5)
    assert deep["bed"] == 3 and np.isnan(deep["speed"])
    assert lookup.under(0.6, 0.25) is None

    # only the beds asked for are looked at
    assert om.LumenLookup(nodes, segments, beds=(3,)).under(-0.4, 0.0) is None
    assert om.LumenLookup(nodes, segments, beds=(3,)).under(0.6, 0.5)["bed"] == 3
    assert om.LumenLookup(nodes, segments, beds=(2, 3)).under(-0.7, 0.0)["speed"] == 9.0


def test_what_a_rendering_shows_is_set_beside_the_vessel_under_it() -> None:
    nodes, segments = crossing_vessels()
    lookup = om.LumenLookup(nodes, segments)
    # A picture of 300 pixels of 10 um about (0.3, -0.2): column j lies at x = 0.3 - 1.5 +
    # (j + 0.5) / 100, row i at y = -0.2 + 1.5 - (i + 0.5) / 100, +y at the top.
    ridge_over_a = {"row": 129.0, "col": 69.0, "brightness": 100.0, "fwhm_um": 20.0}
    ridge_over_nothing = {"row": 10.0, "col": 10.0, "brightness": 90.0, "fwhm_um": 18.0}
    piece_over_b = {"row": 70.0, "col": 140.0, "plateau": 190.0, "fwhm_um": 45.0}
    result = {
        "V": 200.0,
        "_aux": {
            "ridge_detail": [{**ridge_over_a, "mo_width_um": 12.5}, ridge_over_nothing],
            "wide_detail": [piece_over_b],
        },
    }

    rows = om.in_situ_rows(result, 10.0, lookup, (0.3, -0.2), 3.0)

    assert rows[0] == {
        "what": "ridge",
        "lumen_um": 6.0,
        "kind": 3,
        "bed": 1,
        "speed": 0.5,
        "fwhm_um": 20.0,
        "mo_width_um": 12.5,
        "brightness_rel": 0.5,
    }
    assert len(rows) == 2 and rows[1]["what"] == "wide"
    assert rows[1]["lumen_um"] == 40.0 and rows[1]["kind"] == 2
    assert rows[1]["brightness_rel"] == 0.95 and np.isnan(rows[1]["mo_width_um"])
    # the same pixels of a field that lies elsewhere are over nothing
    assert om.in_situ_rows(result, 10.0, lookup, (0.3, 1.0), 3.0) == []


def test_the_widening_in_the_rendered_eye_is_summed_up_as_the_study_did() -> None:
    rng = np.random.default_rng(3)
    lumens = rng.uniform(3.6, 38.7, 3000)
    speeds = rng.choice([0.01, 0.03, 0.07, 0.15, 0.3, 0.6, 1.5], lumens.size)
    rows = [
        {
            "what": "ridge",
            "lumen_um": lumen,
            "kind": 3,
            "bed": 1,
            "speed": speed,
            "fwhm_um": lumen + 8.0,
            # built in: a widening of 7 um that falls by 0.1 um per um of lumen, SD 0.5 um
            "mo_width_um": lumen + 7.0 - 0.1 * (lumen - 14.2) + rng.normal(0, 0.5),
            # and capillaries that are dimmer the slower their blood is
            "brightness_rel": 0.2 + 0.3 * min(speed, 1.0),
        }
        for lumen, speed in zip(lumens, speeds)
    ]
    rows += [{**rows[0], "lumen_um": 50.0, "mo_width_um": float("nan")}] * 6

    summary = om.in_situ_summary(rows)

    assert summary["vessels"] == 3006
    as_found = summary["as_mo_2016"]
    assert as_found["n"] == 3000
    assert as_found["lumen_mean_um"] == pytest.approx(21.15, abs=0.5)  # as they are: uniform
    assert as_found["widening_slope_um_per_um"] == pytest.approx(-0.1, abs=0.005)
    assert as_found["widening_mean_um"] == pytest.approx(7.0 - 0.1 * (21.15 - 14.2), abs=0.1)
    assert as_found["correlation_of_widening_with_lumen"] < -0.8
    # weighted to the lumens of the study, whose mean is 14.2 um, the widening is the 7 um
    weighted = summary["as_mo_2016_with_mo_lumens"]
    assert weighted["lumen_mean_um"] == pytest.approx(14.2, abs=0.5)
    assert weighted["lumen_sd_um"] == pytest.approx(6.3, abs=0.5)
    assert weighted["widening_mean_um"] == pytest.approx(7.0, abs=0.1)
    assert weighted["widening_slope_um_per_um"] == pytest.approx(-0.1, abs=0.01)
    assert weighted["apparent_mean_um"] == pytest.approx(
        weighted["lumen_mean_um"] + weighted["widening_mean_um"]
    )
    assert 100 < weighted["effective_n"] < 3000
    assert summary["lumens_14_to_38p7_um"]["widening_mean_um"] < 7.0
    assert summary["lumens_3p6_to_14_um"]["widening_mean_um"] > 7.0

    bins = summary["by_lumen"]
    assert [b["lumen_from_um"] for b in bins] == list(om.LUMEN_BINS_UM[:-1])
    assert sum(b["n"] for b in bins) == 3006
    for b in bins[:-1]:
        assert b["lumen_from_um"] <= b["lumen_median_um"] < b["lumen_to_um"]
        assert b["fwhm_median_um"] == pytest.approx(b["lumen_median_um"] + 8.0, abs=1e-9)
        assert b["widening_mo_sd_um"] < 1.0
    assert np.isnan(bins[-1]["mo_width_median_um"]) and bins[-1]["n"] == 6

    by_speed = summary["capillary_ridges_by_speed"]
    assert [b["speed_from_mm_s"] for b in by_speed] == [0.0, 0.02, 0.05, 0.1, 0.2, 0.4, 0.8]
    assert [b["brightness_rel_median"] for b in by_speed] == pytest.approx(
        [0.2 + 0.3 * speed for speed in (0.01, 0.03, 0.07, 0.15, 0.3, 0.6, 1.0)]
    )
    assert summary["capillary_ridges_share_slower_than_0p05_mm_s"] == pytest.approx(
        2 / 7, abs=0.05
    )

    # few vessels: what cannot be said is left out
    few = om.in_situ_summary(rows[:12])
    assert few["vessels"] == 12 and "as_mo_2016" not in few
    assert "capillary_ridges_by_speed" not in few
    assert om.in_situ_summary([]) == {"vessels": 0, "by_lumen": []}
    # a widening that is the same for every lumen has no correlation with it: NaN, no error
    quarters = [round(4 * row["lumen_um"]) / 4 for row in rows[:400]]  # sums without rounding
    flat = [
        {**row, "lumen_um": lumen, "mo_width_um": lumen + 5.75}
        for row, lumen in zip(rows, quarters)
    ]
    assert np.isnan(
        om.in_situ_summary(flat)["as_mo_2016"]["correlation_of_widening_with_lumen"]
    )


# ----------------------------------------------------------------------------
# bench: phantoms of straight vessels and the readings of the published studies
# ----------------------------------------------------------------------------
def vessels_of(nodes: pd.DataFrame, segments: pd.DataFrame) -> list[dict[str, Any]]:
    """The straight vessels of a phantom, read from its tables: for each the nodes in their
    order along it, a point on it, its unit normal, and what its pieces say of it."""
    number = np.where(segments["strand"] >= 0, segments["strand"], segments["tree_segment"])
    vessels = []
    for vessel in np.unique(number):
        pieces = segments[number == vessel]
        ids = np.unique(pieces[["a", "b"]].to_numpy())
        xy = nodes.loc[ids, ["x", "y"]].to_numpy()
        xy = xy[np.argsort(xy @ np.array([0.3, 1.0]))]  # no phantom vessel runs along x
        tangent = (xy[-1] - xy[0]) / np.hypot(*(xy[-1] - xy[0]))
        vessels.append(
            {
                "xy": xy,
                "point": xy.mean(axis=0),
                "normal": np.array([tangent[1], -tangent[0]]),
                "lumen_um": 2000.0 * float(pieces["radius"].iloc[0]),
                "depth_um": 1000.0 * float(nodes.loc[ids, "depth"].iloc[0]),
                "pieces": pieces,
            }
        )
    return vessels


def drawn(
    nodes: pd.DataFrame,
    segments: pd.DataFrame,
    meta: dict[str, Any],
    pixels: int,
    law: Callable[[float], tuple[float, float]],
    edge_sd_um: float = 4.0,
) -> np.ndarray:
    """A picture of a phantom, read from its tables: every vessel a band with error-function
    edges whose width and peak ``law`` gives for its lumen, on a background of 0."""
    side = meta["field"]["side"]
    um = 1000.0 * side / pixels
    rr, cc = np.indices((pixels, pixels), dtype=float)
    x = (cc + 0.5) * um / 1000.0 - side / 2
    y = side / 2 - (rr + 0.5) * um / 1000.0
    img = np.zeros((pixels, pixels))
    s = np.sqrt(2.0) * edge_sd_um
    for vessel in vessels_of(nodes, segments):
        (px, py), (nx, ny) = vessel["point"], vessel["normal"]
        d = np.abs((x - px) * nx + (y - py) * ny) * 1000.0
        width, peak = law(vessel["lumen_um"])
        img = np.maximum(
            img, peak * 0.5 * (erf((d + width / 2) / s) - erf((d - width / 2) / s))
        )
    return img


def test_a_phantom_is_a_network_of_the_exchange_format() -> None:
    lumens = [*om.MO_LUMENS_UM, 64.0]
    speeds = [0.0, 0.1, 0.3, 1.0] + [float("nan")] * 10

    nodes, segments, meta, places = om.parallel_vessels(lumens, 3.0, 10.0, speeds=speeds)

    interchange.validate(nodes, segments, meta)
    assert json.loads(json.dumps(meta, allow_nan=False)) == meta
    assert meta["field"] == {
        "centre": [0.0, 0.0],
        "side": 3.0,
        "margin": 0.4,
        "built_beyond": 0.0,
        "to_fine_edge": 0.0,
    }
    assert meta["avascular_zone"]["outline_mm"] is None
    # no landmark of an eye lies in the field, and the eye is one of average caliber
    assert (
        min(np.abs(meta["anat"]["fovea"])) > 50.0 and min(np.abs(meta["anat"]["disc"])) > 50.0
    )
    assert meta["anat"]["eye"] == {"caliber": 1.0, "vein_to_artery": 1.0}
    # no flow was solved: a vessel has the speed that it was given, which is the speed
    # of its red cells, and the description says so
    assert meta["flow"] == {
        "solved": False,
        "note": om.PHANTOM_FLOW_NOTE,
        "cell_free_layer_um": 0.0,
    }
    assert (
        "no flow was solved" in meta["flow"]["note"] and "was given" in meta["flow"]["note"]
    )

    # pieces of 10 um, which the instrument takes: a piece lies in one or two cells
    place = nodes[["x", "y", "depth"]].to_numpy()
    length = np.linalg.norm(place[segments["a"]] - place[segments["b"]], axis=1)
    assert length == pytest.approx(0.010, abs=1e-12)
    half = 3.0 / 2 + 0.4
    middle = (place[segments["a"]] + place[segments["b"]]) / 2
    assert np.abs(middle[:, :2]).max() <= half + 1e-9

    vessels = vessels_of(nodes, segments)
    assert [
        v["lumen_um"] for v in sorted(vessels, key=lambda v: v["point"][0])
    ] == pytest.approx(lumens)
    tangent = np.array([np.sin(np.radians(10.0)), np.cos(np.radians(10.0))])
    normal = np.array([np.cos(np.radians(10.0)), -np.sin(np.radians(10.0))])
    spacing = 3.0 * 0.86 / 14
    # the roles of a drawn vessel and of a capillary of a bed, as the instrument finds
    # them in the tables of the format
    drawn_role, capillary_role = roles()
    for k, (vessel, (point, along, across)) in enumerate(
        zip(sorted(vessels, key=lambda v: v["point"][0]), places, strict=True)
    ):
        # the place that is handed back: a point on the vessel, its tangent and its normal
        assert along == pytest.approx(tangent) and across == pytest.approx(normal)
        assert point == pytest.approx((k - 6.5) * spacing * normal)
        # every node lies on that line, and the vessel runs through field and margin
        off_the_line = (vessel["xy"] - point) @ across
        assert np.abs(off_the_line).max() < 1e-12
        reach = (vessel["xy"] - point) @ along
        assert np.diff(reach) == pytest.approx(0.010, abs=1e-12)
        for end in (vessel["xy"][0], vessel["xy"][-1]):  # each within a piece of the border
            assert half - 0.010 < np.abs(end).max() < half + 0.010
        assert vessel["depth_um"] == pytest.approx(62.0)
        pieces = vessel["pieces"]
        capillary = lumens[k] < 10.5
        assert set(pieces["kind"]) == {interchange.CAPILLARY if capillary else 1}
        assert set(pieces["role"]) == {capillary_role if capillary else drawn_role}
        assert set(pieces["bed"]) == {1} and set(pieces["pathway"]) == {-1}
        assert set(pieces["strand"]) == {k if capillary else -1}
        assert set(pieces["tree_segment"]) == {-1 if capillary else k}
        if np.isnan(speeds[k]):
            assert pieces["speed"].isna().all() and pieces["flow"].isna().all()
        else:
            assert set(pieces["speed"]) == {speeds[k]}
            assert pieces["flow"].to_numpy() == pytest.approx(
                speeds[k] * np.pi * (lumens[k] / 2000.0) ** 2
            )

    # A vessel that the field with its margin does not reach has no piece in the network: of
    # nine vessels 700 um apart the outer two pass the corners of the square at a distance.
    far, apart, description, places = om.parallel_vessels(
        [20.0] * 9, 3.0, 35.0, 115.0, spacing_um=700.0
    )
    interchange.validate(far, apart, description)
    assert len(places) == 9 and len(vessels_of(far, apart)) == 7
    assert set(apart["tree_segment"]) == set(range(1, 8))
    assert set(far["depth"]) == {0.115}


@pytest.mark.parametrize("table, written", [("thirteen", (0, 9)), ("twelve", (0, 7))])
def test_a_phantom_has_the_roles_of_the_table_in_force(
    monkeypatch: pytest.MonkeyPatch, table: str, written: tuple[int, int]
) -> None:
    """A phantom finds the two roles that it writes in the tables of the format, by what
    a role is and not by a number or a name: with either table of roles in the place of
    the format's own, the thirteen with which the measures were built and the twelve
    with which the capillary beds are written, it is a network of the format."""
    names = list(with_roles(monkeypatch, table))
    drawn_role, capillary_role = written

    nodes, segments, meta, _ = om.parallel_vessels([6.5, 45.0], 1.0, 10.0, speeds=[1.0, 12.0])
    empty = om.empty_field(1.0)

    interchange.validate(nodes, segments, meta)
    interchange.validate(*empty)
    capillary = segments["kind"].to_numpy() == interchange.CAPILLARY
    assert capillary.any() and not capillary.all()
    assert np.array_equal(segments["role"], np.where(capillary, capillary_role, drawn_role))
    assert set(empty[1]["role"]) == {capillary_role}
    assert meta["roles"] == names == empty[2]["roles"]
    assert names[capillary_role] == "capillary of a bed"
    # the lookup of the measures, given the tables
    tables = (interchange.TREE_ROLES, interchange.ROLE_KINDS, interchange.ROLE_BEDS)
    assert om._roles_written(*tables) == written == roles()


def test_a_field_without_vessels_holds_one_piece_far_from_the_field() -> None:
    for side in (3.0, 6.0):
        nodes, segments, meta = om.empty_field(side)

        interchange.validate(nodes, segments, meta)
        assert len(segments) == 1 and len(nodes) == 2
        assert meta["field"]["side"] == side
        # no instrument reads so far beyond its field: the widest border is 0.161 mm
        nearest = np.abs(nodes[["x", "y"]].to_numpy()).min() - side / 2
        assert nearest == pytest.approx(0.38, abs=1e-9)
        assert segments["kind"].item() == interchange.CAPILLARY
        assert np.isnan(segments["speed"].item())


def test_a_profile_across_a_phantom_vessel_gives_its_width_and_its_peak() -> None:
    lumens = [20.0, 30.0, 45.0, 64.0]
    nodes, segments, meta, places = om.parallel_vessels(lumens, 3.0, 10.0)
    # built in: a band 6 um wider than the lumen with edges of an SD of 4 um, peak 1 above 0.15
    linear = 0.15 + drawn(nodes, segments, meta, 304, lambda lumen: (lumen + 6.0, 1.0))
    um = 3000.0 / 304

    for place, lumen in zip(places, lumens):
        profiles, across, spacing = om.profiles_across(linear, 3.0, *place, 100.0, 1.5)
        assert spacing == pytest.approx(um) and across[[0, -1]].tolist() == [-100.0, 100.0]
        assert profiles.shape == (len(np.arange(-0.75, 0.75, um / 1000.0)), 401)
        read = om.read_profile(profiles.mean(axis=0), across, lumen, spacing)
        # the bilinear reading blurs an edge of an SD of 4 um to hypot(4, pixel / sqrt 6)
        s = np.sqrt(2.0) * np.hypot(4.0, um / np.sqrt(6.0))
        half_width = (lumen + 6.0) / 2
        top = 0.15 + erf(half_width / s)
        assert read["peak"] == pytest.approx(top, abs=0.01)
        assert read["base"] == pytest.approx(0.15, abs=0.005)
        assert abs(read["centre_um"]) <= lumen / 2
        # what a ridge of a picture reads: the mean within half a pixel of the centre
        beside = np.linspace(-um / 2, um / 2, 201)
        as_read = 0.5 * (erf((beside + half_width) / s) - erf((beside - half_width) / s))
        assert read["ridge_reading"] == pytest.approx(0.15 + as_read.mean(), abs=0.01)
        assert read["ridge_reading"] <= read["peak"] + 1e-9
        # the blur of the bilinear reading widens an edge, not the width at half height
        assert read["fwhm_um"] == pytest.approx(lumen + 6.0, abs=0.7)
        assert read["derivative_um"] == pytest.approx(lumen + 6.0, abs=2.5)


def test_vessels_are_read_from_a_renderer_as_the_study_of_the_widening_read_them() -> None:
    asked = []

    def render(
        nodes: pd.DataFrame, segments: pd.DataFrame, meta: dict[str, Any], seed: int
    ) -> dict[str, np.ndarray]:
        """Bands 6 um wider than their lumen; thin ones dimmer; a little noise by the seed."""
        asked.append(
            (meta["parameters"]["angle_deg"], len(meta["parameters"]["lumens_um"]), seed)
        )
        linear = 0.15 + drawn(
            nodes,
            segments,
            meta,
            304,
            lambda lumen: (lumen + 6.0, min(1.0, 0.25 + lumen / 40.0)),
        )
        if seed:
            linear = linear * np.random.default_rng(seed).gamma(
                1 / 0.05**2, 0.05**2, linear.shape
            )
        return {"linear": linear, "picture": eight_bit(180.0 * linear)}

    lumens = list(om.MO_LUMENS_UM)
    tables = om.vessel_tables(render, lumens, 3.0, readings=("picture", "linear", "enlarged"))

    # two angles; the thirteen lumens share a field with the vessel that gives the plateau
    assert asked == [(10.0, 14, 0), (35.0, 14, 0)]
    assert set(tables) == {"picture", "linear", "enlarged"}
    for reading, rows in tables.items():
        scale = 1.0 if reading == "linear" else 180.0
        assert [row["lumen_um"] for row in rows] == lumens
        assert all(row["pieces"] == 2 for row in rows)
        # a bicubic enlargement overshoots beside an edge, by a hundredth of the step here
        assert rows[0]["plateau"] == pytest.approx(
            1.15 * scale, rel=0.015 if reading == "enlarged" else 1e-3
        )
        wide = [row for row in rows if row["lumen_um"] >= 20.0]
        for row in wide:
            assert row["widening_fwhm_um"] == pytest.approx(6.0, abs=1.0)
            assert row["widening_derivative_um"] == pytest.approx(6.0, abs=3.0)
            assert row["widening_fwhm_um"] == row["fwhm_um"] - row["lumen_um"]
        # a thin vessel is dimmer, as built: its peak over the plateau, both above the base
        peak_of_thin = 0.25 + 3.6 / 40.0
        assert rows[0]["peak_over_plateau"] < peak_of_thin < rows[-1]["peak_over_plateau"]
        assert rows[-1]["peak_over_plateau"] == pytest.approx(1.0, abs=0.02)
        assert rows[-1]["reading_over_plateau"] == pytest.approx(1.0, abs=0.02)
        assert "speed_mm_s" not in rows[0] and "peak_sd" not in rows[0]

    # pieces of 100 um over two seeds: the spread within a lumen comes with the means
    asked.clear()
    pieces = om.vessel_tables(render, lumens[-3:], 3.0, seeds=(1, 2), piece_um=100.0)[
        "picture"
    ]
    assert asked == [(10.0, 4, 1), (10.0, 4, 2), (35.0, 4, 1), (35.0, 4, 2)]
    assert all(row["pieces"] == 2 * 2 * (152 // 10) for row in pieces)
    assert all(
        0.0 < row["fwhm_um_sd"] < 3.0 and row["fwhm_um_min"] < row["fwhm_um"]
        for row in pieces
    )
    # speeds are handed on to the phantom and to the rows
    asked.clear()
    seen = []

    def render_speeds(
        nodes: pd.DataFrame, segments: pd.DataFrame, meta: dict[str, Any], seed: int
    ) -> dict[str, np.ndarray]:
        seen.append(sorted(segments["speed"].dropna().unique().tolist()))
        return render(nodes, segments, meta, seed)

    rows = om.vessel_tables(
        render_speeds, [6.0, 6.0, 30.0], 3.0, (10.0,), speeds=[0.0, 0.1, 1.0]
    )
    assert seen == [[0.0, 0.1, 1.0]]
    assert [row["speed_mm_s"] for row in rows["picture"]] == [0.0, 0.1, 1.0]


def test_the_widening_is_weighted_to_the_lumens_of_the_study() -> None:
    grid = np.arange(0.05, 60.0, 0.1)
    weights = om.mo_weights(grid.copy())

    assert weights.sum() == pytest.approx(1.0)
    assert (
        not weights[(grid < 3.6) | (grid > 38.7)].any()
        and (weights[(grid > 3.6) & (grid < 38.7)] > 0).all()
    )
    mean = float(np.sum(weights * grid))
    sd = float(np.sqrt(np.sum(weights * (grid - mean) ** 2)))
    # a gamma distribution of the mean and SD of the study, cut at its least and greatest lumen
    assert mean == pytest.approx(14.2, abs=0.3) and sd == pytest.approx(6.3, abs=0.3)

    lumens = np.array(om.MO_LUMENS_UM)
    rows = [
        {
            "lumen_um": lumen,
            "widening_derivative_um": 7.0 - 0.15 * (lumen - 14.2),
            "fwhm_um": 0.0,
        }
        for lumen in lumens
    ]
    sample = om.as_mo_sample(rows)
    fine = np.arange(3.6, 38.7 + 1e-9, 0.1)
    expected = float(np.sum(om.mo_weights(fine.copy()) * (7.0 - 0.15 * (fine - 14.2))))
    assert (
        sample["widening_mean_um"] == pytest.approx(expected) == pytest.approx(7.0, abs=0.05)
    )
    assert sample["widening_slope_um_per_um"] == pytest.approx(-0.15)
    assert sample["widening_at_3p6_um"] == pytest.approx(7.0 + 0.15 * 10.6)
    assert sample["widening_at_14p2_um"] == pytest.approx(7.0)
    assert sample["widening_at_38p7_um"] == pytest.approx(7.0 - 0.15 * 24.5)
    assert sample["apparent_mean_um"] == pytest.approx(mean + expected, abs=0.02)
    assert sample["apparent_at_3p6_um"] == pytest.approx(3.6 + 7.0 + 0.15 * 10.6)
    assert sample["widening_sd_from_lumen_um"] == pytest.approx(0.15 * sd, abs=0.02)
    assert "widening_sd_um" not in sample
    # against the two numbers of the study: 7.0 um is not within 0.8 um of 5.7, -0.15 not flat
    assert not om.BENCH["B1"].near(sample["widening_mean_um"])
    assert not om.BENCH["B2"].near(sample["widening_slope_um_per_um"])
    assert om.BENCH["B1"].near(6.4) and om.BENCH["B2"].near(-0.09)

    # by another width, and with the spread of pieces within a lumen
    for row in rows:
        row.update(
            widening_fwhm_um=9.0,
            derivative_um_sd=2.0,
            derivative_um_min=row["lumen_um"] + 1.0,
        )
    assert om.as_mo_sample(rows, "widening_fwhm_um")["widening_mean_um"] == pytest.approx(9.0)
    with_pieces = om.as_mo_sample(rows)
    assert with_pieces["widening_sd_um"] == pytest.approx(np.hypot(0.15 * sd, 2.0), abs=0.02)
    assert with_pieces["smallest_piece_um"] == pytest.approx(4.6)

    # each lumen once: the plain summary over the rows
    for row in rows:
        row["derivative_um"] = row["lumen_um"] + row["widening_derivative_um"]
    plain = om.mo_summary(rows)
    widening = 7.0 - 0.15 * (lumens - 14.2)
    assert plain["widening_mean_um"] == pytest.approx(widening.mean())
    assert plain["widening_sd_over_lumens_um"] == pytest.approx(widening.std())
    assert plain["widening_slope_um_per_um"] == pytest.approx(-0.15)
    assert plain["widening_at_first_lumen_um"] == pytest.approx(widening[0])
    assert plain["widening_at_last_lumen_um"] == pytest.approx(widening[-1])
    assert plain["smallest_width_um"] == pytest.approx(3.6 + widening[0])
    assert plain["widening_from_14um_mean_um"] == pytest.approx(
        widening[lumens >= 14.0].mean()
    )
    assert plain["widening_below_10um_mean_um"] == pytest.approx(
        widening[lumens < 10.0].mean()
    )


def test_the_flow_response_is_the_peak_of_a_vessel_over_that_of_one_without_a_speed() -> None:
    def render(
        nodes: pd.DataFrame, segments: pd.DataFrame, meta: dict[str, Any], seed: int
    ) -> dict[str, np.ndarray]:
        """Every vessel as bright as the rule of the flow response makes its speed; a vessel
        without a speed is as bright as a fast one."""
        linear = np.zeros((304, 304))
        for vessel in vessels_of(nodes, segments):
            speed = float(vessel["pieces"]["speed"].iloc[0])
            weight = 1.0 if np.isnan(speed) else 1.0 - float(np.exp(-2.0 * 5.0 * speed / 1.3))
            alone = drawn(
                nodes, vessel["pieces"], meta, 304, lambda lumen: (lumen + 6.0, weight)
            )
            linear = np.maximum(linear, alone)
        return {"linear": 0.1 + linear, "picture": eight_bit(200.0 * (0.1 + linear))}

    speeds = [float("nan"), 0.0, 0.1, 0.3, 1.0]
    rows = om.vessel_tables(render, [30.0] * 5, 3.0, speeds=speeds, readings=("linear",))

    response = om.brightness_relative_to_no_speed(rows["linear"])

    assert response[0] == 1.0
    assert response[1:] == pytest.approx(
        [1.0 - np.exp(-10.0 * speed / 1.3) for speed in speeds[1:]], abs=0.005
    )
    for value, speed in zip(response[1:], ("0", "0.1", "0.3", "1"), strict=True):
        assert om.BENCH["B8"].near(value, speed)
    # a vessel whose blood stands does not show: it has no width, and nothing fails
    assert np.isnan(rows["linear"][1]["fwhm_um"])
    assert not np.isnan(rows["linear"][2]["fwhm_um"])
    # a renderer that reads no speed gives 1 at every speed, which is not the rule
    flat_rows = [{"peak": 0.9, "base": 0.1}] * 3
    assert om.brightness_relative_to_no_speed(flat_rows) == [1.0, 1.0, 1.0]
    assert not om.BENCH["B8"].near(1.0, "0.1")
    # where the vessel without a speed does not show there is nothing to divide by
    unseen = [{"peak": 0.1, "base": 0.1}, {"peak": 0.5, "base": 0.1}]
    assert all(np.isnan(value) for value in om.brightness_relative_to_no_speed(unseen))


def test_a_channel_is_read_by_the_mean_of_its_pixels_above_half_of_its_maximum() -> None:
    pixels, field = 96, 96 * 11.5 / 1000.0
    um = 11.5
    rr, cc = np.indices((pixels, pixels))
    x = (cc + 0.5) * um / 1000.0 - field / 2
    y = field / 2 - (rr + 0.5) * um / 1000.0
    _, _, _, places = om.parallel_vessels([32.0], field, 4.0, 48.0)
    point, tangent, normal = places[0]
    across = np.abs((x - point[0]) * normal[0] + (y - point[1]) * normal[1]) * 1000.0
    # a channel at 0.8 with a rim at 0.5, a dim haze beside it, and something brighter far off
    img = np.where(across <= 16.0, 0.8, np.where(across <= 30.0, 0.3, 0.02))
    rim = (across > 10.0) & (across <= 16.0)
    img[rim] = 0.5
    img[across > 200.0] = 5.0

    value = om.channel_value(img, field, places[0], 32.0)

    along = np.abs((x - point[0]) * tangent[0] + (y - point[1]) * tangent[1])
    read = (across <= 16.0) & (along <= 0.3 * field)
    assert value == pytest.approx(img[read].mean())
    assert 0.5 < value < 0.8


def test_the_channels_of_the_chip_are_asked_of_a_renderer_field_by_field() -> None:
    asked = []

    def render(
        nodes: pd.DataFrame, segments: pd.DataFrame, meta: dict[str, Any], seed: int
    ) -> dict[str, np.ndarray]:
        """A flat channel with a sharp edge that is brighter the wider its lumen is, and
        dimmer the coarser the sampling step, which is the side of the field over 96."""
        step = 1000.0 * meta["field"]["side"] / om.SU_SCANS
        (vessel,) = vessels_of(nodes, segments)
        asked.append((round(step, 6), vessel["lumen_um"], vessel["depth_um"], seed))
        peak = (0.5 + vessel["lumen_um"] / 128.0) * (11.5 / step) ** 0.25
        linear = drawn(
            nodes, segments, meta, om.SU_SCANS, lambda lumen: (lumen + 3 * step, peak), 1e-6
        )
        return {"linear": linear}

    result = om.su_channels(render)

    steps, widths = ["11.5", "17.4", "23.0"], ["8", "12", "24", "32", "64"]
    assert len(asked) == 3 * 5 * 2 and {seed for *_, seed in asked} == {0}
    assert {step for step, *_ in asked} == {11.5, 17.4, 23.0}
    assert all(depth == pytest.approx(48.0) for _, _, depth, _ in asked)
    assert sorted({lumen for _, lumen, _, _ in asked}) == pytest.approx(
        [8.0, 12.0, 24.0, 32.0, 64.0]
    )
    assert list(result["values"]) == steps and list(result["values"]["11.5"]) == widths
    for step in steps:
        factor = (11.5 / float(step)) ** 0.25
        for width in widths:
            built = (0.5 + float(width) / 128.0) * factor
            assert result["values"][step][width] == pytest.approx(built)
            assert result["relative_to_widest"][step][width] == pytest.approx(
                (0.5 + float(width) / 128.0) / 1.0
            )
        assert result["plateau_by_step"][step] == pytest.approx(factor)
    # held against the published channels: 0.5 + 8 / 128 is not within 0.05 of 0.768
    target = om.BENCH["B3"]
    assert not target.near(result["relative_to_widest"]["11.5"]["8"], "8")
    assert target.near(result["relative_to_widest"]["11.5"]["32"] + 0.2, "32")
    assert om.BENCH["B4"].near(result["plateau_by_step"]["23.0"], "23.0")


def test_wide_vessels_are_read_by_the_threshold_of_otsu() -> None:
    lumens = [30.0, 45.0, 75.0]
    field, pixels = 1.2, 120
    nodes, segments, meta, places = om.parallel_vessels(lumens, field, 10.0, spacing_um=300.0)
    # built in: sharp bands 5 um wider than their lumen, at 200 on a background of 20
    img = 20.0 + 180.0 * drawn(
        nodes, segments, meta, pixels, lambda lumen: (lumen + 5.0, 1.0), 0.5
    )

    widths, level = om.otsu_widths(img, field, places, lumens)

    assert 20.0 < level < 200.0
    assert np.array(widths) - np.array(lumens) == pytest.approx(5.0, abs=1.5)

    def render(
        nodes: pd.DataFrame, segments: pd.DataFrame, meta: dict[str, Any], seed: int
    ) -> dict[str, np.ndarray]:
        picture = drawn(nodes, segments, meta, 150, lambda lumen: (lumen + 5.0, 1.0), 0.5)
        return {"picture": eight_bit(20.0 + 180.0 * picture)}

    row = om.yao_widening(render, field_mm=1.5, spacing_um=250.0)

    assert list(row["otsu_widening_um"]) == ["30.0", "37.7", "45.0", "60.8", "75.0"]
    assert list(row["otsu_widening_um"].values()) == pytest.approx([5.0] * 5, abs=1.5)
    assert list(row["half_height_widening_um"].values()) == pytest.approx([5.0] * 5, abs=1.0)
    assert row["otsu_widening_all_um"] == pytest.approx(
        np.mean(list(row["otsu_widening_um"].values()))
    )
    assert row["otsu_widening_below_45_um"] == pytest.approx(
        np.mean([row["otsu_widening_um"][lumen] for lumen in ("30.0", "37.7")])
    )
    assert row["otsu_widening_from_45_um"] == pytest.approx(
        np.mean([row["otsu_widening_um"][lumen] for lumen in ("45.0", "60.8", "75.0")])
    )
    assert 20.0 < row["otsu_level_grey"] < 200.0
    assert om.BENCH["B5"].near(row["otsu_widening_all_um"])


def test_the_background_of_an_empty_field_is_read_in_the_pit_and_outside() -> None:
    n, field = 300, 3.0
    rr, cc = np.indices((n, n))
    radius = np.hypot(rr - (n - 1) / 2, cc - (n - 1) / 2) * field / n
    rng = np.random.default_rng(12)
    pictures = []
    for level in (1.0, 3.0):
        picture = np.where(radius < 0.14, level, 10.0 * level) + rng.normal(0, 0.1, (n, n))
        picture[(radius >= 0.14) & (radius <= 0.6)] = 1e6  # between the two rings: not read
        picture[radius >= 1.3] = -1e6
        pictures.append(picture)

    levels = om.background_levels(pictures, field)

    # the pictures are pooled pixel by pixel: levels 1 and 3 give a mean of 2 and an SD of 1
    assert levels["zone_mean"] == pytest.approx(2.0, abs=0.01)
    assert levels["zone_sd"] == pytest.approx(np.hypot(1.0, 0.1), abs=0.01)
    assert levels["outside_mean"] == pytest.approx(20.0, abs=0.01)
    assert levels["outside_sd"] == pytest.approx(np.hypot(10.0, 0.1), abs=0.01)

    by_strength = {
        "917": {"zone_mean": 0.6, "zone_sd": 0.3, "outside_mean": 1.2, "outside_sd": 0.3},
        "1067": {"zone_mean": 1.0, "zone_sd": 0.4, "outside_mean": 2.0, "outside_sd": 0.5},
        "1217": {"zone_mean": 0.0, "zone_sd": 0.1, "outside_mean": 2.8, "outside_sd": 0.7},
    }
    table = om.background_by_strength(by_strength)
    assert table["zone_mean_relative"] == {"917": 0.6, "1067": 1.0, "1217": 0.0}
    assert table["outside_mean_relative"] == pytest.approx(
        {"917": 0.6, "1067": 1.0, "1217": 1.4}
    )
    assert table["outside_sd_over_mean"] == pytest.approx(
        {"917": 0.25, "1067": 0.25, "1217": 0.25}
    )
    assert table["zone_sd_over_mean"]["917"] == 0.5 and np.isnan(
        table["zone_sd_over_mean"]["1217"]
    )
    assert np.isnan(
        om.background_by_strength(by_strength, "1217")["zone_mean_relative"]["917"]
    )


# The bench a second time: what was published, by condition, and the tolerance of each
# target. A change of a number of the bench is a change of two places.
PUBLISHED = {
    "B1": ({"": 5.7}, 0.8),
    "B2": ({"": 0.0}, 0.1),
    "B3": ({"8": 0.768, "12": 0.837, "24": 0.934, "32": 0.945}, 0.05),
    "B4": ({"17.4": 0.892, "23.0": 0.838}, 0.05),
    "B5": ({"": 4.7}, 1.0),
    "B6": ({"767": 0.55, "917": 0.59, "992": 0.80, "1142": 1.20, "1217": 1.41}, 0.05),
    "B7": ({"917": 0.59, "1067": 0.39, "1217": 0.31}, 0.1),
    "B8": ({"0": 0.0, "0.1": 0.54, "0.3": 0.90, "1": 1.00}, 0.03),
}
PUBLISHED_IN = {
    "B1": "Mo et al. 2016",
    "B2": "Mo et al. 2016",
    "B3": "Su et al. 2016",
    "B4": "Su et al. 2016",
    "B5": "Yao et al. 2021",
    "B6": "Gao et al. 2016",
    "B7": "Gao et al. 2016",
}


def test_the_bench_holds_the_published_numbers_with_their_tolerances() -> None:
    assert (
        list(om.BENCH) == list(PUBLISHED) == ["B1", "B2", "B3", "B4", "B5", "B6", "B7", "B8"]
    )
    for name, target in om.BENCH.items():
        published, tolerance = PUBLISHED[name]
        assert dict(target.published) == published, name
        assert list(target.published) == list(published), name
        assert target.tolerance == tolerance, name
        assert target.quantity and target.unit
        assert target.published_in == PUBLISHED_IN.get(name, target.published_in), name
        # a target is met within its tolerance of the published number, on either side,
        # and not beyond it
        for condition, value in published.items():
            for side in (-1.0, 1.0):
                assert target.near(value + side * 0.99 * tolerance, condition), name
                assert not target.near(value + side * 1.01 * tolerance, condition), name
        # a condition that the target does not have is no condition
        with pytest.raises(ValueError, match="has no number for the condition 'at night'"):
            target.near(1.0, "at night")
    assert "1 - exp(-2 per ms x 5 ms x speed / 1.3 mm/s)" in om.BENCH["B8"].published_in

    # the channels of the chip: 0.278, 0.303, 0.338 and 0.342 over the 0.362 of the widest
    read_on_the_chip = {"8": 0.278, "12": 0.303, "24": 0.338, "32": 0.342}
    for width, value in read_on_the_chip.items():
        assert om.BENCH["B3"].published[width] == pytest.approx(value / 0.362, abs=0.0005)
    # its plateaus of 0.37, 0.33 and 0.31 at sampling steps of 11.5, 17.4 and 23.0 um
    assert om.BENCH["B4"].published == pytest.approx(
        {"17.4": 0.33 / 0.37, "23.0": 0.31 / 0.37}, abs=0.0005
    )
    # the background by the two lines of its study, the mean with a floor of 0.55
    mean_at_1067, _ = om.gao_background(1067.0)
    for strength, published in om.BENCH["B6"].published.items():
        mean, _ = om.gao_background(float(strength))
        assert published == pytest.approx(max(mean / mean_at_1067, 0.55), abs=0.005)
    assert om.gao_background(767.0)[0] / mean_at_1067 == pytest.approx(0.19, abs=0.005)
    for strength, published in om.BENCH["B7"].published.items():
        mean, sd = om.gao_background(float(strength))
        assert published == pytest.approx(sd / mean, abs=0.005)
    # the flow response: 1 - exp(-2 per ms x 5 ms x speed / 1.3 mm/s)
    for speed, published in om.BENCH["B8"].published.items():
        assert published == pytest.approx(
            1 - np.exp(-2.0 * 5.0 * float(speed) / 1.3), abs=0.005
        )
    # the lumens that the readings are made on
    assert (
        om.MO_LUMENS_UM[0] == om.MO_LUMEN_RANGE_UM[0]
        and om.MO_LUMENS_UM[-1] == om.MO_LUMEN_RANGE_UM[1]
    )
    assert (
        om.MO_LUMEN_MEAN_UM in om.MO_LUMENS_UM
        and len(om.MO_LUMENS_UM) == om.VESSELS_PER_FIELD
    )
    assert [f"{width:g}" for width in om.SU_WIDTHS_UM[:-1]] == list(om.BENCH["B3"].published)
    assert [str(step) for step in om.SU_STEPS_UM[1:]] == list(om.BENCH["B4"].published)
    assert om.SU_WIDTHS_UM[-1] == om.PLATEAU_LUMEN_UM == 64.0
