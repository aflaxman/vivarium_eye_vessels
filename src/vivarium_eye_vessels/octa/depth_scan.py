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

PARAMS: dict[str, float] = dict(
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

_FWHM = 2.3548
# um of an A-scan in which the lumen of one vessel is counted
_ABOUT = 60.0


def parameters(params: Mapping[str, Any] | None = None) -> dict[str, Any]:
    """``PARAMS`` with overrides. An unknown name is refused, and a value that is not finite
    or below 0."""
    merged: dict[str, Any] = dict(PARAMS)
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


def _tissue(
    arrays: Mapping[str, np.ndarray], layer_grid: Mapping[str, np.ndarray]
) -> np.ndarray:
    """The reflectance of still tissue in every voxel; none above the retina."""
    cells, rows, columns = arrays["lumen"].shape
    depth_um, y, x = (
        scale * (arrays["origin_mm"][axis] + arrays["step_mm"][axis] * np.arange(number))
        for axis, (number, scale) in enumerate(((cells, 1000.0), (rows, 1.0), (columns, 1.0)))
    )
    zone_um = from_layer_grid(layer_grid).boundary("EZ", x[None, :], y[:, None])
    share = depth_um[:, None, None] / np.maximum(zone_um, 1.0)[None]
    tissue = np.interp(share, (np.arange(len(TISSUE)) + 0.5) / 20.0, TISSUE)
    lines_um = _LINES_FROM_UM + _LINES_STEP_UM * np.arange(len(LINES))
    from_zone_um = depth_um[:, None, None] - zone_um[None]
    tissue = np.maximum(tissue, np.interp(from_zone_um, lines_um, LINES, left=0.0))
    return np.where(share >= 0.0, tissue, 0.0).astype(np.float32)


def expected(
    arrays: Mapping[str, np.ndarray],
    layer_grid: Mapping[str, np.ndarray],
    stripes: np.ndarray,
    params: Mapping[str, Any] | None = None,
) -> tuple[np.ndarray, np.ndarray]:
    """The expected moving power over noise of every voxel, and the part of it that is a false
    copy, for ``stripes``, one number for every row."""
    p = parameters(params)
    step_um, row_um, column_um = (abs(float(step)) * 1000.0 for step in arrays["step_mm"])
    lumen = arrays["lumen"].astype(np.float32) / UNITS
    tissue = 2.0 * _tissue(arrays, layer_grid)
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
    still = p["floor"] + p["leak"] * tissue * np.asarray(stripes, np.float32)[None, :, None]
    return (still + flow + copy).astype(np.float32), copy.astype(np.float32)


def scan(
    arrays: Mapping[str, np.ndarray],
    layer_grid: Mapping[str, np.ndarray],
    seed: int,
    params: Mapping[str, Any] | None = None,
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
    p = parameters(params)
    steps = [abs(float(step)) * 1000.0 for step in arrays["step_mm"]]
    draw = np.random.default_rng([int(seed), 1])
    sd = p["stripe_sd"]
    stripes = np.exp(sd * draw.normal(size=arrays["lumen"].shape[1]) - sd * sd / 2.0)
    power, copy = expected(arrays, layer_grid, stripes, params)

    def widths(across_and_in_depth: tuple[float, float]) -> tuple[float, float, float]:
        across, in_depth = across_and_in_depth
        return in_depth / steps[0], 0.0, across / steps[2]

    with np.errstate(under="ignore"):
        speckle = np.zeros(power.shape, np.float32)
        for _ in range(2):
            field = draw.normal(size=power.shape).astype(np.float32)
            field = gaussian_filter(field, widths(p["grain_um"]))
            speckle += (field / field.std()) ** 2 / 2.0
        flow = gaussian_filter(power * speckle, widths(p["smooth_um"]))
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

The eyes are simulated and healthy. The brightness, the noise and the false copies follow one
real eye, a healthy fovea read as a raw volume of a research system at 1040 nm
(doi:10.6084/m9.figshare.30334420.v1). This is no validated instrument, and no clinical device
writes such a volume. The labels are drawn from the network of vessels, not detected.
"""


def arrays_of_a_file(
    nodes: pd.DataFrame,
    segments: pd.DataFrame,
    meta: Mapping[str, Any],
    layer_grid: Mapping[str, np.ndarray],
    seed: int,
    a_scans: int = 512,
    params: Mapping[str, Any] | None = None,
) -> dict[str, np.ndarray]:
    """The arrays of ``ARRAYS`` for the whole field of a network of the exchange format."""
    if isinstance(a_scans, bool) or not 16 <= int(a_scans) <= MOST_A_SCANS:
        raise ValueError(
            f"A scan in depth has 16 to {MOST_A_SCANS} A-scans; got {a_scans!r}."
        )
    field = meta["field"]
    centre = (float(field["centre"][0]), float(field["centre"][1]))
    drawn = truth.volume(
        nodes, segments, meta, layer_grid, centre, float(field["side"]), int(a_scans)
    )
    made = scan(drawn, layer_grid, seed, params)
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
def main(networks: Path, output_directory: Path, scans: int, seed: int, a_scans: int) -> None:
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
    (output_directory / "README.md").write_text(README.format(rows=rows), encoding="utf-8")
    for prefix in prefixes:
        tables = interchange.load(prefix)
        for number in range(seed, seed + scans):
            path = output_directory / f"{Path(prefix).name}_scan{number}.npz"
            np.savez_compressed(path, **arrays_of_a_file(*tables, number, a_scans))
            click.echo(str(path))


if __name__ == "__main__":
    main()
