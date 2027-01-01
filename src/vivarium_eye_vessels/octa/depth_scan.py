"""A scan in depth: the noisy volume that a research OCTA system would give of a truth volume.

The pictures of the instrument are en face projections, and the truth in depth
(:mod:`~vivarium_eye_vessels.octa.truth`) has no noise. This module draws the volume
between the two: the power of what moves in every voxel, over the power of the noise,
with the grain of a scan, the stripes that the moving eye leaves and the false copies that
every vessel throws on the tissue under it. It has the grid of the truth from which it is
drawn, voxel by voxel, so the arrays of the truth are its labels.

    arrays = truth.volume(nodes, segments, meta, layer_grid, centre_mm, field_mm, a_scans)
    made = depth_scan.scan(arrays, layer_grid, seed)
    made["flow"][k, i, j]        # moving power over noise power
    made["copy"][k, i, j]        # the share of what is expected there that is a false copy

**The rule.** With I the reflectance of still tissue at the voxel, by its share of the way
from the inner limiting membrane to the ellipsoid zone, and o the share of the voxel that
is lumen, the expected power is

    floor + s x (leak x 2 I x stripe + lumen) + copy

- ``s`` is the light that a vessel leaves to what lies under it, exp(-H / ``shadow_um``)
  with H the um of lumen anywhere above: a shadow.
- ``stripe`` is one number for every row, log-normal with a mean of 1 (``stripe_sd``): the
  eye moves between the looks of a row, and still tissue then seems to move.
- ``lumen`` is o x (``capillary`` + ``wide`` x (1 - exp(-(h / ``wide_um``)^2))) under the
  beam, with h the um of lumen about the voxel along its A-scan: a wide vessel is brighter.
- ``copy`` is (1 - o) x 2 I x c. A copy is moving light on still tissue, so it is as bright
  as the tissue on which it falls and dark where that is dark. c adds two terms: ``far`` x
  (1 - exp(-H / ``far_um``)) and ``near`` x (1 - exp(-(n / ``near_um``)^1.5)), n the um of
  lumen above, each um counted less with its distance, by exp(-distance /
  ``near_reach_um``). It was read where it falls, so the shadow is in it.

The expected power is multiplied by a speckle with a mean of 1 that is alike over about a
beam, and smoothed as a scan is.

**What the numbers rest on.** One healthy fovea, read as a raw volume of a research system
at 1040 nm (Jie et al. 2026, doi:10.6084/m9.figshare.30334420.v1). ``TISSUE``, ``LINES``, two
thin bright lines about the ellipsoid zone, by their um from it, ``leak`` and
the two terms of a copy were read on it, and the shadow: under the vessels of the upper beds
that are the widest two, the next three and the next five in a hundred A-scans the
reflectance about the ellipsoid zone is .43, .56 and .71 of that beside them. The brightness of the lumens, the stripes and the
grain were set by hand until a simulated field gave about its numbers. It is one eye and one
device, no part of it was kept back, and no clinical device writes such a volume: it is a
start value for work on depth and no validated instrument. A scan has no blinks, no
displaced rows and no bulk motion along depth, which in that eye moves the surface with all
that lies under it and is gone where depth is counted from the surface. From 38 um below the
ellipsoid zone on the tissue stays as it is there, and nothing flows in the choroid.

**A second device** (``device="plex"``, ``--device plex``). The same rule with the numbers of
``PLEX_PARAMS``, which a search fitted to flow cubes of a PLEX Elite 9000, 3 mm at the fovea of
both eyes of one person (cnzakimuena, Kaggle, CC BY 4.0), on three eyes of the model. Such a cube
is corrected and smoothed by the device: nothing of still tissue moves in it (``leak`` 0), what it
shows where nothing flows depends on the depth (``PLEX_BACKGROUND``, times ``floor``), its
speckle is rougher (``grain_power``) and it is smoothed from row to row too
(``smooth_rows_um``). The tissue has no bright lines, for the cubes were read to .96 of the way to
the ellipsoid zone. ``flow`` is not in the grey values of the device.
:func:`at_the_depths_of_the_device` moves the beds to where they lie in those eyes.
A network that practised on such scans read the eyes of a second person better than one that
practised on the first device (docs/validation.md, 7.15).

Lengths are um. The module loads no Vivarium and no growth engine.

``octa_depth_scan NETWORKS OUT`` writes such scans, with a label for every voxel (``ARRAYS``),
of every network in a directory. ``IN_DEPTH`` holds the numbers of an eye with which its
vessels lie nearer to where the same volume has them, as ``octa_dataset --params`` takes them.
"""

from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path
from typing import Any

import click
import numpy as np
import pandas as pd
from scipy.ndimage import gaussian_filter, uniform_filter1d
from scipy.signal import lfilter
from scipy.special import gamma

from vivarium_eye_vessels.octa import truth
from vivarium_eye_vessels.octa.surfaces import from_layer_grid
from vivarium_eye_vessels.octa.truth import UNITS
from vivarium_eye_vessels.retina import interchange

# the most A-scans along a side: a field of 3 mm then takes 1.4 GB (one field, read once)
MOST_A_SCANS = 512

# the reflectance of still tissue over the noise, in twentieths of the way from the inner
# limiting membrane to the ellipsoid zone; the last two twentieths have the lines below
TISSUE: tuple[float, ...] = (
    *(38.8, 64.5, 17.2, 12.0, 11.8, 12.8, 16.6, 17.7, 11.5, 6.2),
    *(5.8, 8.7, 14.2, 9.7, 5.0, 4.0, 3.6, 3.1),
)

# the same by the um from the ellipsoid zone, every 2 um from -26 to 38: two thin lines, one of
# them more than a hundred times as bright as the tissue above it. The larger of the two counts
_LINES_FROM_UM, _LINES_STEP_UM = -26.0, 2.0
LINES: tuple[float, ...] = (
    *(2.7, 3.4, 4.7, 7.3, 10.7, 12.7, 12.0, 9.9, 8.1, 7.4, 7.9),
    *(9.0, 10.6, 14.9, 32.5, 115.4, 438.0, 1106.4, 1708.4, 1690.0, 1101.1, 508.4),
    *(197.0, 103.8, 87.2, 92.8, 116.1, 176.3, 311.3, 520.3, 750.4, 866.5, 803.5),
)

PARAMS: dict[str, Any] = dict(
    # power over the noise: of a voxel without tissue, of a capillary that fills its voxel,
    # and what a wide vessel has more, by the um of lumen over which it comes to have it
    floor=2.9,
    capillary=95.0,
    wide=230.0,
    wide_um=20.0,
    # the share of the still tissue that seems to move, and the standard deviation of the
    # logarithm of that from row to row
    leak=0.05,
    stripe_sd=1.0,
    # the two terms of a false copy
    far=1.6,
    far_um=160.0,
    near=1.5,
    near_um=18.0,
    near_reach_um=60.0,
    # um of lumen above by which the light that comes back falls to 1/e, its shadow; 0 for none
    shadow_um=33.0,
    # um: full width of the beam at half its height, and of a resolution cell in depth
    beam_um=7.7,
    axial_um=3.5,
    # um: over which the speckle is alike, across and in depth (standard deviations), and
    # over which a scan is smoothed after it
    grain_um=(4.7, 1.0),
    smooth_um=(4.2, 3.0),
    # the power to which the speckle is raised, its mean kept at 1: above 1 it is rougher
    grain_power=1.0,
    # um: over which a scan is smoothed from row to row as well
    smooth_rows_um=0.0,
)

# The parameters of an eye that is grown for work in depth. With the numbers of the package the
# wide vessels of a field at the fovea lie at .08 to .10 of the way from the inner limiting
# membrane to the ellipsoid zone, with these at .15 to .26; in the one real eye at .15 to .30.
# The numbers of the beds let the fine vessels of the two deeper beds keep their direction and
# their distance much as in that eye. ``deep_eyes_differ`` 0 is needed for them, so that every
# eye has its deepest bed by the same numbers.
# They are not the numbers of the package because pictures of the superficial slab that were
# made with them were called real less often (docs/validation.md, 7.13).
IN_DEPTH: dict[str, dict[str, Any]] = {
    "layers": {
        "with_bed": [40.0, 80.0],
        "svp_level": [0.45, 0.45, 15.0, 25.0, 0.18, 0.1, 1.05],
        "dcp_depth": [-1.0, 6.0],
    },
    "capillaries": {
        "middle_line_amount": 1.1,
        "middle_line_lumen": 1.15,
        "middle_level_um": 7.0,
        "deep_eyes_differ": 0,
        "downhill_from_mm2": 0.0,
        "deep_line_amount": 1.35,
        "deep_line_lumen": 0.95,
        "deep_held_um": [7.0, 13.0],
        "deep_line_wander_deg": 35.0,
        "deep_line_around": 0.3,
        "crown_arms": [2, 3],
        "crown_long": 0.07,
        "crown_trunk": [0.05, 0.15],
    },
}

# ----------------------------------------------------------------------------
# a second device: the flow cube of a PLEX Elite 9000
# ----------------------------------------------------------------------------
# the reflectance of still tissue, in fortieths of the way from the inner limiting membrane to
# the ellipsoid zone
PLEX_TISSUE: tuple[float, ...] = (
    *(13.8, 21.2, 21.5, 19.0, 16.3, 14.4, 13.0, 12.1, 11.7, 11.5),
    *(11.5, 11.5, 11.9, 12.4, 12.8, 13.0, 12.6, 11.6, 10.2, 9.0),
    *(8.4, 8.5, 9.1, 9.9, 10.7, 11.0, 10.1, 8.5, 7.4, 6.8),
    *(6.6, 6.5, 6.3, 6.1, 6.2, 7.4, 8.5, 8.5, 15.5, 35.7),
)

# what such a cube shows where nothing flows, in twentieths of the same way
PLEX_BACKGROUND: tuple[float, ...] = (
    *(2.58, 3.38, 4.81, 5.51, 6.4, 6.86, 6.78, 6.52, 6.36, 6.29),
    *(6.2, 6.25, 6.31, 6.12, 5.44, 4.75, 4.91, 5.41, 4.53, 3.16),
)

# shares of that way at which the beds of an eye with the numbers of ``IN_DEPTH`` lie, and at
# which they lie in the eyes on which the device was read
PLEX_DEPTHS: tuple[tuple[float, ...], tuple[float, ...]] = (
    (0.0, 0.24, 0.39, 0.54, 0.97, 1.2),
    (0.0, 0.26, 0.44, 0.59, 0.97, 1.2),
)

PLEX_PARAMS: dict[str, Any] = dict(
    # times ``PLEX_BACKGROUND``, which has the scale of the cube in it
    floor=1.0,
    capillary=34.1,
    wide=336.0,
    wide_um=27.4,
    # the cube is corrected for the movement of still tissue
    leak=0.0,
    stripe_sd=0.0,
    far=2.99,
    far_um=102.0,
    near=2.55,
    near_um=14.3,
    near_reach_um=73.8,
    shadow_um=46.3,
    beam_um=13.6,
    axial_um=6.0,
    grain_um=(5.06, 1.5),
    grain_power=1.549,
    smooth_um=(7.68, 4.08),
    smooth_rows_um=6.74,
)

# the devices by their names: the numbers of each are its defaults
DEVICES: dict[str, dict[str, Any]] = {"research": PARAMS, "plex": PLEX_PARAMS}

_FWHM = 2.3548
# um of an A-scan in which the lumen of one vessel is counted
_ABOUT = 60.0


def parameters(
    params: Mapping[str, Any] | None = None, device: str = "research"
) -> dict[str, Any]:
    """The numbers of a device with overrides. An unknown name is refused, and a value that is
    not finite or below 0."""
    if device not in DEVICES:
        raise ValueError(
            f"No device {device!r} is known in depth; there are {list(DEVICES)}."
        )
    merged: dict[str, Any] = dict(DEVICES[device])
    for name, value in (params or {}).items():
        if name not in PARAMS:
            raise ValueError(
                f"A scan in depth has no parameter {name!r}; it has {list(PARAMS)}."
            )
        if np.shape(value) != np.shape(PARAMS[name]):
            raise ValueError(
                f"Parameter {name!r} of a scan in depth is like {PARAMS[name]!r}."
            )
        numbers = np.asarray(value)
        if (
            numbers.dtype.kind not in "iuf"
            or not np.isfinite(numbers).all()
            or (numbers < 0).any()
        ):
            raise ValueError(
                f"Parameter {name!r} of a scan in depth is a number from 0 up; got {value!r}."
            )
        if name in ("wide_um", "far_um", "near_um", "near_reach_um") and value == 0:
            raise ValueError(f"Parameter {name!r} of a scan in depth is a length above 0.")
        merged[name] = value
    return merged


def _from_the_surface(
    arrays: Mapping[str, np.ndarray], layer_grid: Mapping[str, np.ndarray]
) -> tuple[np.ndarray, np.ndarray]:
    """The um of every sheet below the inner limiting membrane, and of the ellipsoid zone in
    every A-scan."""
    cells, rows, columns = arrays["lumen"].shape
    depth_um, y, x = (
        scale * (arrays["origin_mm"][axis] + arrays["step_mm"][axis] * np.arange(number))
        for axis, (number, scale) in enumerate(((cells, 1000.0), (rows, 1.0), (columns, 1.0)))
    )
    zone_um = from_layer_grid(layer_grid).boundary("EZ", x[None, :], y[:, None])
    return depth_um, zone_um


def _tissue(
    arrays: Mapping[str, np.ndarray], layer_grid: Mapping[str, np.ndarray], device: str
) -> tuple[np.ndarray, np.ndarray | float]:
    """The reflectance of still tissue in every voxel, none above the retina, and how many
    times the floor lies there."""
    depth_um, zone_um = _from_the_surface(arrays, layer_grid)
    share = depth_um[:, None, None] / np.maximum(zone_um, 1.0)[None]
    if device == "plex":
        tissue = np.interp(share, (np.arange(40) + 0.5) / 40.0, PLEX_TISSUE)
        background = np.interp(share, (np.arange(20) + 0.75) / 20.0, PLEX_BACKGROUND)
        return (
            np.where(share >= 0.0, tissue, 0.0).astype(np.float32),
            background.astype(np.float32),
        )
    tissue = np.interp(share, (np.arange(len(TISSUE)) + 0.5) / 20.0, TISSUE)
    lines_um = _LINES_FROM_UM + _LINES_STEP_UM * np.arange(len(LINES))
    from_zone_um = depth_um[:, None, None] - zone_um[None]
    tissue = np.maximum(tissue, np.interp(from_zone_um, lines_um, LINES, left=0.0))
    return np.where(share >= 0.0, tissue, 0.0).astype(np.float32), 1.0


def at_the_depths_of_the_device(
    arrays: Mapping[str, np.ndarray], layer_grid: Mapping[str, np.ndarray]
) -> dict[str, np.ndarray]:
    """The truth ``arrays`` with every A-scan stretched, so that beds at the first shares of
    ``PLEX_DEPTHS`` lie at the second. Lumen is taken between two voxels, a label from the
    nearest, so the arrays stay labels of each other."""
    depth_um, zone_um = _from_the_surface(arrays, layer_grid)
    zone_um = np.maximum(zone_um, 1.0)
    cells = len(depth_um)
    built, device = PLEX_DEPTHS
    from_um = (
        np.interp(depth_um[:, None, None] / zone_um[None], device, built) * zone_um[None]
    )
    above_all = depth_um[:, None, None] < 0.0
    from_um = np.where(above_all, depth_um[:, None, None], from_um)
    place = np.clip((from_um - depth_um[0]) / (depth_um[1] - depth_um[0]), 0, cells - 1)
    low = np.minimum(place.astype(np.intp), cells - 2)
    nearest = np.rint(place).astype(np.intp)
    moved = dict(arrays)
    for name, held in arrays.items():
        if held.shape != arrays["lumen"].shape:
            continue
        if name == "lumen":
            part = place - low
            upper, lower = (np.take_along_axis(held, low + k, 0) for k in (0, 1))
            moved[name] = np.rint(upper * (1.0 - part) + lower * part).astype(held.dtype)
        else:
            moved[name] = np.take_along_axis(held, nearest, 0)
    return moved


def expected(
    arrays: Mapping[str, np.ndarray],
    layer_grid: Mapping[str, np.ndarray],
    stripes: np.ndarray,
    params: Mapping[str, Any] | None = None,
    device: str = "research",
) -> tuple[np.ndarray, np.ndarray]:
    """The expected moving power over noise of every voxel, and the part of it that is a false
    copy, for ``stripes``, one number for every row."""
    p = parameters(params, device)
    step_um, row_um, column_um = (abs(float(step)) * 1000.0 for step in arrays["step_mm"])
    lumen = arrays["lumen"].astype(np.float32) / UNITS
    tissue, background = _tissue(arrays, layer_grid, device)
    tissue = 2.0 * tissue
    beam = p["beam_um"] / _FWHM
    across = (0.0, beam / row_um, beam / column_um)
    along = max(1, round(_ABOUT / step_um))
    with np.errstate(under="ignore"):
        about = uniform_filter1d(lumen, along, axis=0, mode="constant") * along * step_um
        blood = p["capillary"] + p["wide"] * (1.0 - np.exp(-((about / p["wide_um"]) ** 2)))
        in_depth = p["axial_um"] / _FWHM / step_um
        over = np.cumsum(lumen, axis=0) - lumen
        light = np.ones(1, np.float32)
        if p["shadow_um"] > 0:
            light = np.exp(-over * step_um / p["shadow_um"]).astype(np.float32)
        flow = gaussian_filter(lumen * blood * light, (in_depth, *across[1:]))
        fading = float(np.exp(-step_um / p["near_reach_um"]))
        close = lfilter([0.0, fading], [1.0, -fading], lumen, axis=0)
        weight = p["far"] * (1.0 - np.exp(-over * step_um / p["far_um"]))
        weight += p["near"] * (1.0 - np.exp(-((close * step_um / p["near_um"]) ** 1.5)))
        copy = (1.0 - lumen) * gaussian_filter(weight.astype(np.float32), across) * tissue
        if light.size > 1:
            tissue = tissue * gaussian_filter(light, across)
    still = (
        p["floor"] * background
        + p["leak"] * tissue * np.asarray(stripes, np.float32)[None, :, None]
    )
    return (still + flow + copy).astype(np.float32), copy.astype(np.float32)


def scan(
    arrays: Mapping[str, np.ndarray],
    layer_grid: Mapping[str, np.ndarray],
    seed: int,
    params: Mapping[str, Any] | None = None,
    device: str = "research",
) -> dict[str, np.ndarray]:
    """One scan in depth of the truth ``arrays`` of a field at rest.

    ``flow`` is the moving power over noise of every voxel (32-bit), ``copy`` the share of
    the power that is expected there which is a false copy of a vessel above, and
    ``stripes`` the number of every row. The axes and the grid are those of ``arrays``. The
    same arguments give the same scan.
    """
    if isinstance(seed, bool) or not isinstance(seed, (int, np.integer)) or seed < 0:
        raise ValueError(
            f"The seed of a scan in depth is a whole number from 0 up; got {seed!r}."
        )
    p = parameters(params, device)
    steps = [abs(float(step)) * 1000.0 for step in arrays["step_mm"]]
    draw = np.random.default_rng([int(seed), 1])
    sd = p["stripe_sd"]
    stripes = np.exp(sd * draw.normal(size=arrays["lumen"].shape[1]) - sd * sd / 2.0)
    power, copy = expected(arrays, layer_grid, stripes, params, device)

    def widths(
        across_and_in_depth: tuple[float, float], rows_um: float = 0.0
    ) -> tuple[float, float, float]:
        across, in_depth = across_and_in_depth
        return in_depth / steps[0], rows_um / steps[1], across / steps[2]

    with np.errstate(under="ignore"):
        speckle = np.zeros(power.shape, np.float32)
        for _ in range(2):
            field = draw.normal(size=power.shape).astype(np.float32)
            field = gaussian_filter(field, widths(p["grain_um"]))
            speckle += (field / field.std()) ** 2 / 2.0
        if p["grain_power"] != 1:
            # the sum of two squares has an exponential law, whose moments are those of gamma
            speckle **= p["grain_power"]
            speckle /= gamma(1.0 + p["grain_power"])
        flow = gaussian_filter(power * speckle, widths(p["smooth_um"], p["smooth_rows_um"]))
        share = copy / power
    return {"flow": flow, "copy": share, "stripes": stripes.astype(np.float32)}


# ----------------------------------------------------------------------------
# files
# ----------------------------------------------------------------------------
# what a file holds: its unit or codes, and what it means
ARRAYS: dict[str, str] = {
    "flow": "power over noise; what the scan measures: the moving power of the voxel",
    "copy": "share x 255; how much of the power expected in the voxel is a false copy of a "
    "vessel above",
    "lumen": "share x 255; how much of the voxel is lumen",
    "vessel": "0 or 1; 1 where the voxel is at least half lumen or on a centre line",
    "kind": "1 artery, 2 vein, 3 capillary, 0 no lumen; of the widest vessel in the voxel",
    "bed": "0 nerve fibre layer, 1 superficial, 2 intermediate, 3 deep, -1 none; of the widest "
    "vessel in the voxel",
    "origin_mm": "mm; depth, y and x of the centre of the first voxel",
    "step_mm": "mm; one step along depth, rows and columns",
}

README = """# Scans in depth of simulated eyes

Every `.npz` holds one simulated scan and its labels, on one grid with the axes (depth, row,
column). Depth is counted downward from the inner limiting membrane.

| array | what it holds |
|---|---|
{rows}

The eyes are simulated and healthy. {device} This is no validated instrument. The labels are
drawn from the network of vessels, not detected.
"""

# what a README says of each device
OF_THE_DEVICE: dict[str, str] = {
    "research": "The brightness, the noise and the false copies follow one\nreal eye, a healthy "
    "fovea read as a raw volume of a research system at 1040 nm\n"
    "(doi:10.6084/m9.figshare.30334420.v1). No clinical device writes such a volume.",
    "plex": "The brightness, the noise and the false copies were\nfitted to the flow cubes of "
    "both eyes of one person, scanned with a PLEX Elite 9000 (cnzakimuena,\nKaggle, CC BY 4.0). "
    "`flow` has a scale of its own and not the grey values of such a cube: bring\nboth to the "
    "same distribution by rank before one is used for the other. Every A-scan and its labels\n"
    "are stretched a little, so that the beds lie where they lie in those eyes.",
}


def arrays_of_a_file(
    nodes: pd.DataFrame,
    segments: pd.DataFrame,
    meta: Mapping[str, Any],
    layer_grid: Mapping[str, np.ndarray],
    seed: int,
    a_scans: int = 512,
    params: Mapping[str, Any] | None = None,
    device: str = "research",
) -> dict[str, np.ndarray]:
    """The arrays of ``ARRAYS`` for the whole field of a network of the exchange format."""
    if isinstance(a_scans, bool) or not 16 <= int(a_scans) <= MOST_A_SCANS:
        raise ValueError(
            f"A scan in depth has 16 to {MOST_A_SCANS} A-scans; got {a_scans!r}."
        )
    parameters(params, device)
    field = meta["field"]
    centre = (float(field["centre"][0]), float(field["centre"][1]))
    drawn = truth.volume(
        nodes, segments, meta, layer_grid, centre, float(field["side"]), int(a_scans)
    )
    if device == "plex":
        drawn = at_the_depths_of_the_device(drawn, layer_grid)
    made = scan(drawn, layer_grid, seed, params, device)
    return {
        "flow": np.minimum(made["flow"], 60000.0).astype(np.float16),
        "copy": np.rint(255.0 * made["copy"]).astype(np.uint8),
        "lumen": np.rint(255.0 / truth.UNITS * drawn["lumen"]).astype(np.uint8),
        **{name: drawn[name] for name in ("vessel", "kind", "bed", "origin_mm", "step_mm")},
    }


@click.command()
@click.argument("networks", type=click.Path(exists=True, file_okay=False, path_type=Path))
@click.argument("output_directory", type=click.Path(file_okay=False, path_type=Path))
@click.option(
    "--scans", default=1, show_default=True, type=click.IntRange(1), help="Per field."
)
@click.option(
    "--seed", default=0, show_default=True, type=click.IntRange(0), help="Of the first."
)
@click.option(
    "--a-scans",
    default=512,
    show_default=True,
    type=click.IntRange(16, MOST_A_SCANS),
    help="Along each side of a field.",
)
@click.option(
    "--device",
    default="research",
    show_default=True,
    type=click.Choice(list(DEVICES)),
    help="Whose brightness, noise and false copies a scan has.",
)
def main(
    networks: Path, output_directory: Path, scans: int, seed: int, a_scans: int, device: str
) -> None:
    """Write noisy scans in depth, with a label for every voxel, of every network in NETWORKS,
    such as the directory networks/ of a data set of octa_dataset."""
    ending = "_nodes.parquet"
    prefixes = [str(path)[: -len(ending)] for path in sorted(networks.glob("*" + ending))]
    if not prefixes:
        raise click.ClickException(f"{networks} holds no network (*{ending}).")
    if output_directory.exists() and any(output_directory.iterdir()):
        raise click.ClickException(f"{output_directory} is not empty.")
    output_directory.mkdir(parents=True, exist_ok=True)
    rows = "\n".join(f"| `{name}` | {says} |" for name, says in ARRAYS.items())
    text = README.format(rows=rows, device=OF_THE_DEVICE[device])
    (output_directory / "README.md").write_text(text, encoding="utf-8")
    for prefix in prefixes:
        tables = interchange.load(prefix)
        for number in range(seed, seed + scans):
            path = output_directory / f"{Path(prefix).name}_scan{number}.npz"
            np.savez_compressed(
                path, **arrays_of_a_file(*tables, number, a_scans, device=device)
            )
            click.echo(str(path))


if __name__ == "__main__":
    main()
