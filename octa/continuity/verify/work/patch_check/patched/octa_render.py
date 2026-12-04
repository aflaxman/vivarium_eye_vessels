"""The one renderer through which every capillary-bed design of round 2 is judged.

    import octa_render as R
    net = R.load_network(PREFIX)                    # PREFIX_nodes.parquet, PREFIX_segments.parquet, PREFIX.json, PREFIX_layers.npz
    scene = R.build_scene(net, "angiovue_3mm")      # geometry: once per network and device (both forms)
    shot = R.render(scene, seed=1, form="all")      # every capillary
    lost = R.render(scene, seed=1, form="loss")     # after the stand-in loss of capillaries
    shot.images["superficial"], shot.images["deep"], shot.images["all"]      # uint8, the device's grid
    lab = R.labels(scene, shot)                     # what the picture shows, on its grid

    python octa_render.py PREFIX DEVICE OUT_DIR [--seed 1] [--forms all,loss] [--name NAME] [--no-labels]

The chain is the core chain of the instrument specification (design/instrument_spec.md, final form of
3 December 2026, sections 3.2 to 3.11), without motion:

  network, bed-coded (every bed at a depth of its own, so that a flat cut holds whole beds: `bed_code`)
  -> occupancy and looks of depth cells of 5 um on a fine grid of a quarter of the A-scan pitch (3.2)
  -> beam (Gaussian, 8.6 um FWHM) and its travel during an A-scan, per cell (3.4)
  -> overlap law per cell in the plane, s = m / (B (1 - o) + o), no thinning in depth (3.4)
  -> an A-scan sees the first 8 looks of blood; log-normal speckle per cell, the largest of the looks of
     the lumen in the cell, before the maximum over the cells of a slab (3.7)
  -> mean of the volumes, smoothing
  -> tails under the vessels above the deep slab, static noise of two depth zones, removal (3.8, 3.9)
  -> the display of the device (3.11).

Two modes. "judging" (the default) is that chain: what the designs are looked at through, every picture
in two forms. "experiment" is the chain as it stood in the experiments E3 and E6 of version 1 of the
specification, to the letter (one look per touched cell, no limit, B 0.32 and speckle 0.45 on every device,
their exponential noise, their display, their random streams): it exists so that their tables can be
reproduced. `_occupancy`, `_sample`, the E3 branch of `_signals` and `_speckle` are copies of
`spec_work/scripts/e3_core_chain.py`; the looks are a port of `answer_work/scripts/chain2.py`, the script
behind the numbers of the final text.

Nothing here knows which design a network comes from. Lengths are um unless a name says mm; depth is below
the inner limiting membrane; a picture has +y at the top and positive x (the disc) at the right.
"""
from __future__ import annotations

import argparse
import io
import json
import sys
import time
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Any, Callable

import numpy as np
import pandas as pd
from PIL import Image
from scipy import ndimage as ndi
from scipy.signal import lfilter
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.special import gamma as gamma_fn
from scipy.special import ndtr, ndtri

ARTERY, VEIN, CAPILLARY = 1, 2, 3
FINE = 4  # fine pixels per A-scan
MARGIN = 8 * FINE  # fine pixels round the field
DZ_UM = 5.0
Z0_UM = -10.0
CELLS = 42  # depth cells from 10 um above the ILM to 200 um below it
BEAM_FWHM_UM = 8.6
SCAN_DUTY = 0.85
E3_OVERLAP_B = 0.32  # experiment mode: the constants of E3 and E6, on every device
E3_SPECKLE_CV = 0.45
E3_SPECKLE_RHO = 0.15
E3_NOISE_SCALE = 0.0084  # mean of the exponential noise of one cell
CELL_FREE_UM = 0.9
ALPHA_PER_MS, V_REF = 2.0, 1.3
BEDS = (0, 1, 2, 3, 4)  # nerve fibre layer, superficial, intermediate, deep, between beds
BED_NAMES = {0: "nerve fibre layer", 1: "superficial", 2: "intermediate", 3: "deep", 4: "between beds"}
KINDS = ("large", "capillary")  # kind 1 or 2 of the network; kind 3
SLABS = ("superficial", "deep", "all")
# Depths (um) of the judge's bed coding (design/judging_instrument/measure_code/render_lib.py): centre of
# each bed and the range a vessel of the bed may lie in.
BED_CENTRE_UM = {0: 14.0, 1: 62.0, 2: 115.0, 3: 157.0}
BED_RANGE_UM = {0: (4.0, 32.0), 1: (20.0, 88.0), 2: (105.0, 124.0), 3: (142.0, 178.0)}
ANGIOVUE_CUT = {"superficial": (-10.0, 102.0), "deep": (102.0, 190.0), "all": (-10.0, 190.0)}
ZEISS_CUT = {"superficial": (-10.0, 140.0), "deep": (140.0, 200.0), "all": (-10.0, 200.0)}
TRACE_TARGET_PX = 1.66  # stroke of Giarratano's hand tracings, regions 1 to 30: area over skeleton length, median (out/real_reference.json)
TRACE_STROKE_PX = 1.60  # width (pixels) at which a visible capillary is drawn, so that the same measure reads the target on rendered regions (out/stroke.json)
VISIBLE_QUANTILE = 0.975  # a ridge is visible if it stands above this quantile of the static noise there


# ----------------------------------------------------------------------------- devices


@dataclass(frozen=True)
class Noise:
    """Static noise of one depth zone after the maximum over its depth cells; levels in units of V (the
    plateau of a wide vessel). One cell: offset + scale * X, X of the family with median 0; the picture
    shows max(0, largest of K values), K = cells_min + cells_per_um * thickness of the zone at the place."""

    family: str  # "laplace" or "normal"
    scale: float
    offset: float
    cells_min: float
    cells_per_um: float
    corr_px: float  # sigma (pixels) of the Gaussian that correlates the field along the rows of the picture (the fast axis)
    corr_slow_px: float | None = None  # the same across the rows; None: as corr_px


@dataclass(frozen=True)
class Device:
    name: str
    field_mm: float
    pixels: int
    volumes: int  # 2: one x-fast and one y-fast volume, merged by their mean
    interscan_ms: float
    smooth_px: float
    slabs: dict  # name -> (top um, bottom um) on bed-coded depths
    beds: dict  # name -> beds the slab holds (the bed rule; documentation and checks)
    # core, judging mode (specification 3.4, 3.7)
    overlap_b: float = 0.32
    speckle_cv: float = 0.45
    speckle_pairs: int = 0  # pairs of repeats behind one look: the look is the estimate's (mean of so many Weibull variates); 0: log-normal, as chapter 3 stood
    speckle_corr: float = 0.15  # AR(1) of the speckle along the fast axis
    looks_max: float = 8.0  # an A-scan sees this many looks of blood, from the top
    # display, judging mode (3.11)
    white: float | None = None  # level (V) shown at grey 255; None: a white per picture (white_at)
    white_at: tuple[float, float] = (99.0, 240.0)  # per picture: this percentile of the superficial picture at this grey
    levels: int = 256
    jpeg: int | None = None
    local_background: tuple[float, float] = (0.0, 0.0)  # amount, sigma (um)
    row_offset_removal: float = 0.0
    gain: dict = field(default_factory=lambda: {"superficial": 1.0, "deep": 1.0, "all": 1.0})  # on in situ flow
    # floor, judging mode (3.8, 3.9)
    noise_inner: Noise | None = None
    noise_outer: Noise | None = None
    tail_weight: float = 0.61  # copy of a vessel in the slab below, as a share of its own (speckled) signal
    removal_residue: float = 0.5  # share of the tail that the removal leaves
    removal_keep: float | None = None  # in situ flow is kept where it exceeds this times the tail; None: the residue
    # stand-in loss of capillaries
    loss_rule: str = "graded"
    loss_number: float = 0.0
    # display of the experiments E3 / E6
    e_p99_grey: float = 209.0
    e_ceiling_at: float = 0.0  # percentile of the superficial picture that reaches the ceiling (grey e_p99_grey + 1)
    e_deep_gain: float = 1.0
    e_local: tuple[float, float] = (0.0, 0.0)  # amount, sigma (pixels)
    e_jpeg: int | None = None

    @property
    def pitch_um(self) -> float:
        return 1000.0 * self.field_mm / self.pixels

    @property
    def fine_um(self) -> float:
        return self.pitch_um / FINE


_TWO_BEDS = {"superficial": (0, 1), "deep": (2, 3), "all": (0, 1, 2, 3)}
_THREE_BEDS = {"superficial": (0, 1, 2), "deep": (3,), "all": (0, 1, 2, 3)}

# Core and slab numbers: the start values of the final specification (3.4, 3.7, 3.9, 3.11). Numbers of the
# floor, the display white and the loss: set by calibrate.py (LOG.md says on which pictures and statistics; out/calibration_DEVICE.json holds them).
DEVICES: dict[str, Device] = {
    "angiovue_3mm": Device(
        name="angiovue_3mm", field_mm=3.0, pixels=304, volumes=2, interscan_ms=5.0, smooth_px=0.5,
        slabs=ANGIOVUE_CUT, beds=_TWO_BEDS,
        overlap_b=0.32, speckle_cv=0.60, speckle_pairs=1, speckle_corr=0.15, looks_max=8.0,
        white=1.243, levels=84, gain={"superficial": 1.0, "deep": 1.25, "all": 1.05},
        noise_inner=Noise("laplace", 0.03084, 0.0, 1.607, 0.07, 0.7349),
        noise_outer=Noise("laplace", 0.05966, 0.0, 6.758, 0.0, 0.613),
        tail_weight=0.61, removal_residue=0.48, loss_number=0.6525,
        e_p99_grey=209.0,
    ),  # fmt: skip
    "triton_3mm": Device(
        name="triton_3mm", field_mm=3.0, pixels=320, volumes=1, interscan_ms=3.7, smooth_px=0.55,
        slabs=ANGIOVUE_CUT, beds=_TWO_BEDS,
        overlap_b=0.50, speckle_cv=0.35, speckle_pairs=3, speckle_corr=0.15, looks_max=8.0,
        white=None, white_at=(99.0, 240.0), jpeg=75, gain={"superficial": 1.0, "deep": 1.25, "all": 1.05},
        noise_inner=Noise("laplace", 0.05116, 0.0, 0.5494, 0.1, 0.6521),
        noise_outer=Noise("laplace", 0.02136, 0.0, 23.76, 0.4, 0.6181),
        tail_weight=0.61, removal_residue=0.48, loss_number=0.2859,
        e_p99_grey=239.0, e_ceiling_at=96.0, e_deep_gain=1.25, e_jpeg=75,
    ),  # fmt: skip
    "plex_3mm": Device(
        name="plex_3mm", field_mm=3.0, pixels=300, volumes=1, interscan_ms=3.5, smooth_px=0.58,
        slabs=ZEISS_CUT, beds=_THREE_BEDS,
        overlap_b=0.55, speckle_cv=0.35, speckle_pairs=3, speckle_corr=0.5, looks_max=8.0,
        white=0.8546, local_background=(0.5825, 60.0), row_offset_removal=0.65,
        noise_inner=Noise("normal", 0.03221, 0.1839, 1.0, 0.0, 0.7501, 0.563),
        noise_outer=Noise("normal", 0.03087, 0.1026, 1.0, 0.0, 0.7142, 0.5589),
        tail_weight=0.61, removal_residue=0.26, loss_number=0.0,
        e_p99_grey=215.0, e_local=(0.35, 6.0),
    ),  # fmt: skip
}


def device(name: str | Device, **changes: Any) -> Device:
    """The named device with the given fields replaced; an unknown name or field raises ValueError."""
    if isinstance(name, Device):
        base = name
    elif name in DEVICES:
        base = DEVICES[name]
    else:
        raise ValueError(f"Unknown device {name!r}; known: {', '.join(DEVICES)}.")
    unknown = sorted(set(changes) - set(Device.__dataclass_fields__))
    if unknown:
        raise ValueError(f"Device has no field {', '.join(unknown)}.")
    return replace(base, **changes) if changes else base


def weibull_shape(cv: float) -> float:
    """Shape of the Weibull law whose coefficient of variation is `cv`."""
    lo, hi = 0.3, 50.0
    for _ in range(80):
        k = 0.5 * (lo + hi)
        c = np.sqrt(gamma_fn(1.0 + 2.0 / k) / gamma_fn(1.0 + 1.0 / k) ** 2 - 1.0)
        lo, hi = (k, hi) if c > cv else (lo, k)
    return 0.5 * (lo + hi)


class LookLaw:
    """The distribution of one look as a table of quantiles: the mean of `pairs` independent Weibull variates,
    scaled to mean 1 and to the coefficient of variation `cv` of the look (each variate has cv x sqrt(pairs)).
    It has the low values of the decorrelation estimate of one pair of repeats, which a log-normal law of
    the same spread has not (continuity/model: experiments 6 and 8). The same table on every machine."""

    def __init__(self, cv: float, pairs: int, samples: int = 2_000_000):
        self.cv, self.pairs = cv, pairs
        self.shape = weibull_shape(cv * np.sqrt(pairs))
        rng = np.random.default_rng([20261203, pairs, int(round(1000 * cv))])
        x = rng.weibull(self.shape, size=(samples, pairs)).mean(axis=1)
        x.sort()
        self.table = (x / x.mean()).astype(np.float64)

    def quantile(self, u: np.ndarray) -> np.ndarray:
        return np.interp(u * (len(self.table) - 1), np.arange(len(self.table)), self.table)

    def gain(self, looks: float, points: int = 200001) -> float:
        """Expected largest of `looks` looks (looks may be fractional)."""
        u = (np.arange(points) + 0.5) / points
        return float(np.mean(self.quantile(u ** (1.0 / looks))))


_LOOK_LAWS: dict = {}


def look_law(cv: float, pairs: int) -> LookLaw:
    key = (round(float(cv), 6), int(pairs))
    if key not in _LOOK_LAWS:
        _LOOK_LAWS[key] = LookLaw(float(cv), int(pairs))
    return _LOOK_LAWS[key]


def looks_gain(cv: float, looks: float | np.ndarray, pairs: int = 0) -> float | np.ndarray:
    """Expected largest of `looks` independent looks of mean 1 (specification 3.7); looks may be fractional.
    pairs 0: log-normal looks; from 1 on: the estimate's law (LookLaw). For an array of looks: from a table
    in steps of an eighth of a look, up to 16."""
    if cv <= 0:
        return 1.0 if np.isscalar(looks) else np.ones_like(np.asarray(looks, dtype=float))
    if pairs > 0:
        law = look_law(cv, pairs)
        if np.isscalar(looks):
            return law.gain(float(looks))
        key = (round(float(cv), 6), int(pairs))
        if key not in _GAIN_TABLES:
            steps = np.arange(1, 129) / 8.0
            _GAIN_TABLES[key] = (steps, np.array([law.gain(n, 10001) for n in steps]))
        steps, table = _GAIN_TABLES[key]
        return np.interp(np.asarray(looks, dtype=float), steps, table, left=table[0])
    sd = np.sqrt(np.log(1.0 + cv * cv))
    u = (np.arange(200001) + 0.5) / 200001.0
    if np.isscalar(looks):
        return float(np.mean(np.exp(sd * ndtri(u ** (1.0 / looks)) - 0.5 * sd * sd)))
    key = round(float(cv), 6)
    if key not in _GAIN_TABLES:
        coarse = u[::20]
        steps = np.arange(1, 129) / 8.0
        _GAIN_TABLES[key] = (steps, np.array([np.mean(np.exp(sd * ndtri(coarse ** (1.0 / n)) - 0.5 * sd * sd)) for n in steps]))
    steps, table = _GAIN_TABLES[key]
    return np.interp(np.asarray(looks, dtype=float), steps, table, left=table[0])


_GAIN_TABLES: dict = {}


def plateau_gain(cv: float = 0.45, cells: float = 8.0, pairs: int = 0) -> float:
    """The signal of a vessel with at least `cells` looks after the maximum over its cells: the unit "V"
    of noise and display (specification 3.7)."""
    return float(looks_gain(cv, float(cells), pairs))


# ----------------------------------------------------------------------------- network


@dataclass
class Network:
    nodes: pd.DataFrame
    segments: pd.DataFrame
    meta: dict
    layers: dict | None
    prefix: str
    coded: bool  # the depths are already bed-coded (a copy of the measuring judge's cache)


def load_network(prefix: str | Path) -> Network:
    """Read a network in the exchange format and check what the renderer relies on."""
    prefix = str(prefix)
    nodes = pd.read_parquet(f"{prefix}_nodes.parquet")
    segments = pd.read_parquet(f"{prefix}_segments.parquet")
    meta = json.loads(Path(f"{prefix}.json").read_text())
    layer_path = Path(f"{prefix}_layers.npz")
    layers = None
    if layer_path.exists():
        with np.load(layer_path) as handle:
            layers = {key: handle[key] for key in handle.files}
    net = Network(nodes, segments, meta, layers, prefix, coded="bed_coding" in meta)
    check_network(net)
    return net


def check_network(net: Network) -> None:
    nodes, segments, meta = net.nodes, net.segments, net.meta
    for table, name, columns in ((nodes, "nodes", ("x", "y", "depth")), (segments, "segments", ("a", "b", "radius", "kind", "bed"))):
        missing = [c for c in columns if c not in table.columns]
        if missing:
            raise ValueError(f"{net.prefix}: the {name} table has no column {', '.join(missing)}.")
    if len(segments) == 0:
        raise ValueError(f"{net.prefix}: the segment table is empty.")
    if not np.array_equal(nodes.index.to_numpy(), np.arange(len(nodes))):
        raise ValueError(f"{net.prefix}: node ids must be 0 to n - 1 in order.")
    for column in ("a", "b"):
        ends = segments[column].to_numpy()
        if ends.min() < 0 or ends.max() >= len(nodes):
            raise ValueError(f"{net.prefix}: segment column {column} names a node that the node table does not have.")
    radius = segments["radius"].to_numpy(float)
    if not np.isfinite(radius).all() or radius.min() <= 0 or radius.max() > 0.2:
        raise ValueError(f"{net.prefix}: radius must be in mm, above 0 and at most 0.2 (found {np.nanmin(radius):g} to {np.nanmax(radius):g}).")
    depth = nodes["depth"].to_numpy(float)
    used = np.zeros(len(nodes), dtype=bool)
    used[segments["a"].to_numpy()] = True
    used[segments["b"].to_numpy()] = True
    if not np.isfinite(nodes.loc[used, ["x", "y", "depth"]].to_numpy(float)).all():
        raise ValueError(f"{net.prefix}: a node of a segment has a coordinate or a depth that is not finite.")
    if np.nanmin(depth[used]) < -0.3 or np.nanmax(depth[used]) > 1.5:
        raise ValueError(f"{net.prefix}: depth must be in mm below the inner limiting membrane (found {np.nanmin(depth[used]):g} to {np.nanmax(depth[used]):g}).")
    if not set(np.unique(segments["kind"])) <= {ARTERY, VEIN, CAPILLARY}:
        raise ValueError(f"{net.prefix}: kind must be 1 (artery), 2 (vein) or 3 (capillary).")
    if not set(np.unique(segments["bed"])) <= set(BEDS):
        raise ValueError(f"{net.prefix}: bed must be 0 to 4.")
    if "field" not in meta or not {"centre", "side"} <= set(meta["field"]):
        raise ValueError(f"{net.prefix}: the description has no field (centre, side).")


def _surface(x: np.ndarray, y: np.ndarray, z: np.ndarray, cell: float = 0.15) -> Callable:
    """Copy of render_lib._surface: smooth surface z(x, y) through scattered points (median in cells of
    `cell` mm, empty cells filled from the nearest full one, Gaussian of one cell)."""
    x0, y0 = x.min() - cell, y.min() - cell
    nx, ny = int(np.ceil((x.max() - x0) / cell)) + 2, int(np.ceil((y.max() - y0) / cell)) + 2
    ix, iy = ((x - x0) / cell).astype(int), ((y - y0) / cell).astype(int)
    table = pd.DataFrame({"c": iy * nx + ix, "z": z}).groupby("c")["z"].median()
    grid = np.full(nx * ny, np.nan)
    grid[table.index.to_numpy()] = table.to_numpy()
    grid = grid.reshape(ny, nx)
    missing = np.isnan(grid)
    if missing.any():
        nearest = ndi.distance_transform_edt(missing, return_distances=False, return_indices=True)
        grid = grid[tuple(nearest)]
    grid = ndi.gaussian_filter(grid, 1.0, mode="nearest")

    def at(px: np.ndarray, py: np.ndarray) -> np.ndarray:
        u = np.clip((px - x0) / cell - 0.5, 0, nx - 1.001)
        v = np.clip((py - y0) / cell - 0.5, 0, ny - 1.001)
        return ndi.map_coordinates(grid, [v, u], order=1, mode="nearest")

    return at


def bed_code(nodes: pd.DataFrame, segments: pd.DataFrame) -> tuple[np.ndarray, np.ndarray, dict]:
    """The judge's bed coding (copy of render_lib.bed_coded): depths (um) of both ends of every segment
    that depend on its bed only. A segment keeps its place in the plane and its own offset from the local
    centre surface of its bed (so the thickness of a bed stays and the foveal pit is taken out); the bed
    centres are BED_CENTRE_UM, limited to BED_RANGE_UM. Vessels between beds (bed 4) are mapped by the
    piecewise-linear depth map through the local bed centres. Returns (depth of end a, of end b, stats)."""
    a, b = segments["a"].to_numpy(), segments["b"].to_numpy()
    xa, ya, za = (nodes[c].to_numpy(float)[a] for c in ("x", "y", "depth"))
    xb, yb, zb = (nodes[c].to_numpy(float)[b] for c in ("x", "y", "depth"))
    bed = segments["bed"].to_numpy(int)
    kind = segments["kind"].to_numpy(int)
    good = np.isfinite(xa + ya + za + xb + yb + zb)
    surfaces, stats = {}, {}
    for level in (0, 1, 2, 3):
        pick = good & (bed == level) & (kind == CAPILLARY)
        if pick.sum() < 20:
            pick = good & (bed == level)
        if pick.sum() < 20:
            continue
        surfaces[level] = _surface(0.5 * (xa + xb)[pick], 0.5 * (ya + yb)[pick], 500.0 * (za + zb)[pick])
    new_a, new_b = np.empty(len(a)), np.empty(len(a))
    for ends_x, ends_y, ends_z, out in ((xa, ya, za, new_a), (xb, yb, zb, new_b)):
        z_um = 1000.0 * ends_z
        out[:] = z_um
        for level, surface in surfaces.items():
            pick = bed == level
            lo, hi = BED_RANGE_UM[level]
            raw = BED_CENTRE_UM[level] + (z_um[pick] - surface(ends_x[pick], ends_y[pick]))
            stats[f"bed{level}_share_limited"] = float(np.mean((raw < lo) | (raw > hi)))
            out[pick] = np.clip(raw, lo, hi)
        pick = ~np.isin(bed, list(surfaces))
        if pick.any():  # vessels between beds: the monotone map through the local bed centres
            levels = sorted(surfaces)
            local = np.maximum.accumulate(np.array([surfaces[k](ends_x[pick], ends_y[pick]) for k in levels]), axis=0)
            code = np.array([BED_CENTRE_UM[k] for k in levels])
            z = z_um[pick]
            mapped = np.where(z < local[0], code[0] + (z - local[0]), code[-1] + (z - local[-1]))
            for i in range(len(levels) - 1):
                inside = (z >= local[i]) & (z <= local[i + 1])
                t = (z - local[i]) / np.maximum(local[i + 1] - local[i], 1e-6)
                mapped = np.where(inside, code[i] + t * (code[i + 1] - code[i]), mapped)
            out[pick] = np.clip(mapped, 2.0, 200.0)
    stats["segments"] = int(len(a))
    stats["segments_without_coordinates"] = int((~(good & np.isfinite(new_a + new_b))).sum())
    return new_a, new_b, stats


# ----------------------------------------------------------------------------- strands and the loss


def strands(segments: pd.DataFrame, n_nodes: int) -> np.ndarray:
    """Strand of every segment: capillary pieces (kind 3) chained through nodes at which exactly two
    pieces meet, both capillaries. -1 for arteries and veins. Found from the graph alone, so the same
    rule holds for every network whatever columns it carries."""
    a, b = segments["a"].to_numpy(), segments["b"].to_numpy()
    n = len(a)
    capillary = segments["kind"].to_numpy() == CAPILLARY
    ends = np.concatenate([a, b])
    piece = np.concatenate([np.arange(n), np.arange(n)])
    order = np.argsort(ends, kind="stable")
    ends, piece = ends[order], piece[order]
    degree = np.bincount(ends, minlength=n_nodes)
    first = np.nonzero((degree[ends] == 2) & (np.r_[True, ends[1:] != ends[:-1]]))[0]
    one, two = piece[first], piece[first + 1]
    joined = capillary[one] & capillary[two]
    graph = coo_matrix((np.ones(joined.sum(), dtype=np.int8), (one[joined], two[joined])), shape=(n, n))
    _, label = connected_components(graph, directed=False)
    return np.where(capillary, label, -1)


def _mix(z: np.ndarray) -> np.ndarray:
    """splitmix64."""
    z = z + np.uint64(0x9E3779B97F4A7C15)
    z = (z ^ (z >> np.uint64(30))) * np.uint64(0xBF58476D1CE4E5B9)
    z = (z ^ (z >> np.uint64(27))) * np.uint64(0x94D049BB133111EB)
    return z ^ (z >> np.uint64(31))


def place_hash(x_mm: np.ndarray, y_mm: np.ndarray, bed: np.ndarray) -> np.ndarray:
    """A number in [0, 1) from a place in the tissue (0.1 um) and a bed: the same wherever the place is
    looked at from (another field, another device, another numbering of the nodes)."""
    with np.errstate(over="ignore"):
        ix = np.round(np.asarray(x_mm, dtype=float) * 1e4).astype(np.int64).astype(np.uint64)
        iy = np.round(np.asarray(y_mm, dtype=float) * 1e4).astype(np.int64).astype(np.uint64)
        h = _mix(_mix(_mix(ix) ^ iy) ^ np.asarray(bed).astype(np.int64).astype(np.uint64))
    return (h >> np.uint64(11)).astype(np.float64) / float(1 << 53)


def strand_hash(nodes: pd.DataFrame, segments: pd.DataFrame, strand: np.ndarray) -> np.ndarray:
    """Per segment the hash of its strand's place: the mean of the midpoints of the strand's pieces and
    the bed of its first piece. 1.0 (never lost) for arteries and veins."""
    a, b = segments["a"].to_numpy(), segments["b"].to_numpy()
    x, y = nodes["x"].to_numpy(float), nodes["y"].to_numpy(float)
    mx, my = 0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b])
    out = np.ones(len(a))
    pick = strand >= 0
    if not pick.any():
        return out
    ids, inverse = np.unique(strand[pick], return_inverse=True)
    count = np.bincount(inverse)
    cx, cy = np.bincount(inverse, weights=mx[pick]) / count, np.bincount(inverse, weights=my[pick]) / count
    bed = np.zeros(len(ids), dtype=np.int64)
    bed[inverse[::-1]] = segments["bed"].to_numpy()[pick][::-1]  # the bed of the first piece of each strand
    out[pick] = place_hash(cx, cy, bed)[inverse]
    return out


def loss_graded(u: np.ndarray, number: float) -> np.ndarray:
    """The default: the saturating flow response of the specification (weight 1 - exp(-v / v0)) acting on
    a pseudo speed of the strand, v = exp(z) with z standard normal from the hash (median 1, a spread of
    one unit of the natural logarithm). `number` is v0 in units of that median: 0 is no loss; at 0.5 the
    median strand keeps 0.86 of its signal and one strand in seven less than half; at 1.0 the median strand
    keeps 0.63 and one in three less than half."""
    if number <= 0:
        return np.ones_like(u)
    z = ndtri(np.clip(u, 1e-12, 1.0 - 1e-12))
    return np.where(u >= 1.0, 1.0, 1.0 - np.exp(-np.exp(z) / number))


def loss_threshold(u: np.ndarray, number: float) -> np.ndarray:
    """All or nothing: a strand whose hash lies below `number` gives no signal, so `number` is the share of
    the capillary strands that is not shown. Kept for comparison (LOG.md, experiment L)."""
    return (u >= number).astype(float)


# The stand-in is one step: weight per segment from the hash of its strand's place and one number per
# device. A mechanism that replaces it registers here (or passes `weights` to build_scene).
LOSS_RULES: dict[str, Callable[[np.ndarray, float], np.ndarray]] = {"graded": loss_graded, "threshold": loss_threshold}


def flow_weight(segments: pd.DataFrame, interscan_ms: float) -> np.ndarray:
    """The flow response of the specification (3.3) for networks that carry speeds (copy of E3)."""
    speed = segments["speed"].to_numpy(float)
    full = segments["radius"].to_numpy(float) * 1000.0
    red = np.abs(speed) * (full / np.maximum(full - CELL_FREE_UM, 0.5)) ** 2
    return np.where(np.isfinite(speed), 1.0 - np.exp(-ALPHA_PER_MS * interscan_ms * red / V_REF), 1.0)


# ----------------------------------------------------------------------------- scene


@dataclass
class Scene:
    device: Device
    mode: str  # "judging" (the final chain) or "experiment" (E3 / E6)
    name: str
    meta: dict
    centre: tuple[float, float]
    signals: dict  # form -> list (per volume) of float32 (cells, pixels, pixels): noise-free signal of every cell
    lumen_share: list  # judging: per volume, share of the beam over lumen in every cell (O of 3.6)
    looks: list  # judging: per volume, looks of the lumen in every cell (Phi of 3.6)
    thickness: dict  # "inner", "outer" -> (pixels, pixels) um, thickness of the noise zones
    pieces: dict  # per segment in the field: plane ends (pixels), coded depth, radius, kind, bed, weight per form
    layer_maps: dict  # (state, part, kind, bed) -> uint8 (pixels, pixels) lumen coverage x 255; "calibre": part -> um
    counts: dict
    seconds: dict
    cache: dict = field(default_factory=dict)  # looks seen, expected signals, speckle and projections of the last seeds


def _cell_ranges(dev: Device) -> dict:
    """Cells of each slab (by their centres, as E3 picks them) and the two parts the labels use."""
    centre = Z0_UM + DZ_UM * (np.arange(CELLS) + 0.5)
    pick = {name: (centre >= top) & (centre < bottom) for name, (top, bottom) in dev.slabs.items()}
    first_deep = int(np.nonzero(pick["deep"])[0][0])
    last_deep = int(np.nonzero(pick["deep"])[0][-1])
    return {"pick": pick, "superficial": (0, first_deep - 1), "deep": (first_deep, last_deep)}


def _occupancy(ax, ay, az, bx, by, bz, radius_um, f_um: float, n: int, weights: list, final: bool = False, groups=None, parts=None, kept=None, dia_code=None):
    """Coverage (0..255) of every depth cell on the fine grid (copy of e3_core_chain.occupancy), the same
    weighted by each array of `weights` (E3's "moving"); `final` (the final text of 3.2): also the looks
    (x 100) of the lumen in every cell (port of chain2.occupancy_looks), and a lumen narrower than a fine
    pixel covers at most its width; with `groups`, lumen coverage on the fine grid by part of the depth axis,
    group and whether the piece is kept by the loss, for the labels."""
    cover = np.zeros((CELLS, n, n), dtype=np.uint8)
    moving = [np.zeros((CELLS, n, n), dtype=np.uint8) for _ in weights]
    looks = np.zeros((CELLS, n, n), dtype=np.uint8) if final else None
    layer = calibre = None
    if groups is not None:
        layer = np.zeros((2, len(parts), int(groups.max()) + 1, n, n), dtype=np.uint8)  # state (kept, lost), part, group
        calibre = np.zeros((len(parts), n, n), dtype=np.uint8)
    drawn = outside = 0
    for i in range(len(ax)):
        r_um = radius_um[i]
        if not np.isfinite(r_um) or r_um <= 0.2:
            continue
        r = r_um / f_um
        x0, x1 = int(np.floor(min(ax[i], bx[i]) - r - 1)), int(np.ceil(max(ax[i], bx[i]) + r + 1))
        y0, y1 = int(np.floor(min(ay[i], by[i]) - r - 1)), int(np.ceil(max(ay[i], by[i]) + r + 1))
        x0, x1, y0, y1 = max(x0, 0), min(x1, n), max(y0, 0), min(y1, n)
        if x1 <= x0 or y1 <= y0:
            continue
        px = np.arange(x0, x1) + 0.5 - ax[i]
        py = (np.arange(y0, y1) + 0.5 - ay[i])[:, None]
        dx, dy = bx[i] - ax[i], by[i] - ay[i]
        l2 = dx * dx + dy * dy
        t = np.clip((px * dx + py * dy) / l2, 0.0, 1.0) if l2 > 1e-9 else np.zeros((y1 - y0, x1 - x0))
        dist = np.hypot(px - t * dx, py - t * dy)
        cov = np.clip(r - dist + 0.5, 0.0, min(1.0, 2.0 * r) if final else 1.0)
        mask = cov > 0
        if not mask.any():
            continue
        zc = az[i] + t * (bz[i] - az[i])
        h = np.sqrt(np.maximum(r_um * r_um - (dist * f_um) ** 2, 0.0))
        klo = np.floor((zc - h - Z0_UM) / DZ_UM).astype(int)
        khi = np.floor((zc + h - Z0_UM) / DZ_UM).astype(int)
        k_first, k_last = int(klo[mask].min()), int(khi[mask].max())
        if k_first < 0 or k_last > CELLS - 1:
            outside += 1
        value = np.round(cov * 255.0).astype(np.uint8)
        wvalues = [np.round(cov * w[i] * 255.0).astype(np.uint8) for w in weights]
        if final:
            per_um = np.maximum(1.0 / DZ_UM, 1.0 / np.maximum(2.0 * h, 1e-9))  # one look per 5 um of height and at least one
        for k in range(max(k_first, 0), min(k_last, CELLS - 1) + 1):
            m = mask & (klo <= k) & (khi >= k)
            if m.any():
                sub = cover[k, y0:y1, x0:x1]
                np.maximum(sub, value * m, out=sub)
                for stack, wvalue in zip(moving, wvalues):
                    sub = stack[k, y0:y1, x0:x1]
                    np.maximum(sub, wvalue * m, out=sub)
                if final:
                    top = Z0_UM + DZ_UM * k
                    hk = np.clip(np.minimum(zc + h, top + DZ_UM) - np.maximum(zc - h, top), 0.0, DZ_UM)
                    phi = np.where(h > 1e-6, hk * per_um, 1.0)
                    sub = looks[k, y0:y1, x0:x1]
                    np.maximum(sub, np.clip(np.round(100.0 * phi), 0, 255).astype(np.uint8) * m, out=sub)
        if layer is not None:
            state = 0 if kept[i] else 1
            for p, (lo, hi) in enumerate(parts):
                if k_first > hi or k_last < lo:
                    continue
                m = mask & (klo <= hi) & (khi >= lo)
                sub = layer[state, p, groups[i], y0:y1, x0:x1]
                np.maximum(sub, value * m, out=sub)
                if state == 0:
                    sub = calibre[p, y0:y1, x0:x1]
                    np.maximum(sub, dia_code[i] * (m & (cov >= 0.5)), out=sub)
        drawn += 1
    return cover, moving, looks, layer, calibre, {"drawn": drawn, "outside_depth_axis": outside}


def _sample(fine: np.ndarray) -> np.ndarray:
    """Values at the A-scan centres: mean of the four fine pixels round each centre (copy of E3)."""
    c = fine[MARGIN:-MARGIN, MARGIN:-MARGIN]
    return 0.25 * (c[1::FINE, 1::FINE] + c[2::FINE, 1::FINE] + c[1::FINE, 2::FINE] + c[2::FINE, 2::FINE])


def _block_mean(fine: np.ndarray) -> np.ndarray:
    """Mean of each block of 4 x 4 fine pixels of the field: the share of a picture pixel (labels)."""
    c = fine[MARGIN:-MARGIN, MARGIN:-MARGIN]
    p = c.shape[0] // FINE
    return c.reshape(p, FINE, p, FINE).mean(axis=(1, 3))


def _signals(cover: np.ndarray, moving: list, looks: np.ndarray | None, dev: Device, overlap_b: float) -> tuple[list, list, list]:
    """Per volume and cell at the A-scans: the noise-free signal of every form (form 0: the full lumen,
    form j + 1: the j-th weighted coverage; copy of e3_core_chain.signals), and with `looks` the share of
    the beam over lumen and the looks of that lumen (port of chain2.signals_looks).
    Returns (signals[form][volume], lumen_share[volume], looks[volume])."""
    f_um = dev.fine_um
    sigma = BEAM_FWHM_UM / 2.3548 / f_um
    sweep = SCAN_DUTY * FINE  # travel of the beam during one A-scan, fine pixels
    fast = float(np.hypot(sigma, sweep / np.sqrt(12.0)))
    out = [[] for _ in range(1 + len(moving))]
    shares, seen = [], []
    for fast_axis in (1, 0)[: dev.volumes]:
        stacks = [np.zeros((CELLS, dev.pixels, dev.pixels), dtype=np.float32) for _ in out]
        share = np.zeros((CELLS, dev.pixels, dev.pixels), dtype=np.float32) if looks is not None else None
        look = np.zeros((CELLS, dev.pixels, dev.pixels), dtype=np.float32) if looks is not None else None
        sig = (sigma, fast) if fast_axis == 1 else (fast, sigma)
        for k in range(CELLS):
            if not cover[k].any():
                continue
            c = cover[k].astype(np.float32) / 255.0
            o = ndi.gaussian_filter(c, sig, mode="constant")
            denominator = overlap_b * (1.0 - o) + o + 1e-12
            stacks[0][k] = _sample(o / denominator)
            for j, stack in enumerate(moving):
                og = ndi.gaussian_filter(stack[k].astype(np.float32) / 255.0, sig, mode="constant")
                stacks[j + 1][k] = _sample(og / denominator)
            if looks is not None:
                share[k] = _sample(o)
                lf = _sample(ndi.gaussian_filter(c * (looks[k].astype(np.float32) / 100.0), sig, mode="constant"))
                look[k] = np.where(share[k] > 1e-6, lf / np.maximum(share[k], 1e-6), 0.0)
        for form, stack in zip(out, stacks):
            form.append(stack)
        shares.append(share)
        seen.append(look)
    return out, shares, seen


def _zone_thickness(net: Network, dev: Device, centre: tuple[float, float]) -> tuple[dict, str]:
    """Thickness (um) of the two noise zones at every A-scan: inner from the ILM to 9 um above IPL/INL,
    outer from there to 9 um below OPL/ONL, read from the layer file of the network. Without a layer
    file: the export prototype's profile round the outline of the avascular zone."""
    p = dev.pixels
    pitch = dev.pitch_um / 1000.0
    x = centre[0] - dev.field_mm / 2 + (np.arange(p) + 0.5) * pitch
    y = centre[1] + dev.field_mm / 2 - (np.arange(p) + 0.5) * pitch
    gx, gy = np.meshgrid(x, y)
    layers = net.layers
    if layers is not None and {"x", "y", "z_ipl_inl", "z_opl_onl"} <= set(layers):
        lx, ly = layers["x"].astype(float), layers["y"].astype(float)
        u = np.clip((gx - lx[0]) / (lx[1] - lx[0]), 0, len(lx) - 1)
        v = np.clip((gy - ly[0]) / (ly[1] - ly[0]), 0, len(ly) - 1)
        ipl = 1000.0 * ndi.map_coordinates(layers["z_ipl_inl"].astype(float), [v, u], order=1, mode="nearest")
        opl = 1000.0 * ndi.map_coordinates(layers["z_opl_onl"].astype(float), [v, u], order=1, mode="nearest")
        cut = np.maximum(ipl - 9.0, 0.0)
        return {"inner": cut, "outer": np.maximum(opl + 9.0 - cut, 0.0)}, "layer file"
    outline = np.array(net.meta.get("avascular_zone_outline_deg_mm", []), dtype=float)
    fovea = np.array(net.meta.get("anat", {}).get("fovea", [0.0, 0.0]), dtype=float)
    radius = np.hypot(gx - fovea[0], gy - fovea[1])
    if outline.size:
        angle = np.rad2deg(np.arctan2(gy - fovea[1], gx - fovea[0])) % 360.0
        limit = np.interp(angle, np.append(outline[:, 0], 360.0 + outline[0, 0]), np.append(outline[:, 1], outline[0, 1]), period=360.0)
    else:
        limit = np.full_like(radius, 0.28)
    rho = radius / limit
    tissue = np.where(rho < 1.0, 0.78 * np.clip((rho - 0.35) / 0.65, 0.0, 1.0) ** 3, 0.78 + 0.22 * np.clip((rho - 1.0) / 0.5, 0.0, 1.0))
    return {"inner": 102.0 * tissue, "outer": 18.0 + 70.0 * tissue}, "profile round the zone outline (no layer file)"


def build_scene(
    net: Network,
    dev: str | Device,
    loss_number: float | None = None,
    loss_rule: str | None = None,
    weights: dict | None = None,
    flow: bool = False,
    label_layers: bool = True,
    name: str | None = None,
    mode: str = "judging",
) -> Scene:
    """Everything that does not depend on a single scan. Forms of the scene: "all" (every capillary at
    full signal) and "loss" (the device's stand-in loss; the same as "all" when its number is 0).
    weights: other forms as {name: weight per segment (0 to 1)}; they replace "loss".
    flow=True adds the form "flow": the flow response of the specification from the speeds of the network
    (experiments E3 and E6 on round 1 networks).
    mode: "judging" builds the cells of the final chain (looks; the device's overlap constant);
    "experiment" those of E3 / E6 (no looks; B 0.32; no loss unless a number is given). A scene is rendered
    in the mode it was built for."""
    dev = device(dev)
    if mode not in ("judging", "experiment"):
        raise ValueError("mode must be 'judging' or 'experiment'.")
    start = time.time()
    nodes, segments, meta = net.nodes, net.segments, net.meta
    centre = (float(meta["field"]["centre"][0]), float(meta["field"]["centre"][1]))
    margin = float(meta["field"].get("margin", 0.0))
    reach = dev.field_mm / 2 + MARGIN * dev.fine_um / 1000.0
    have = float(meta["field"]["side"]) / 2 + margin
    if dev.field_mm / 2 > float(meta["field"]["side"]) / 2 + 1e-9:
        raise ValueError(f"{net.prefix}: the field of the network ({meta['field']['side']} mm) is smaller than the field of {dev.name}.")
    a, b = segments["a"].to_numpy(), segments["b"].to_numpy()
    x, y = nodes["x"].to_numpy(float), nodes["y"].to_numpy(float)
    if net.coded:
        z = nodes["depth"].to_numpy(float) * 1000.0
        za, zb, coding = z[a], z[b], dict(meta.get("bed_coding", {}), source="already bed-coded")
    else:
        za, zb, coding = bed_code(nodes, segments)
    strand = strands(segments, len(nodes))
    u = strand_hash(nodes, segments, strand)
    rule = dev.loss_rule if loss_rule is None else loss_rule
    number = (0.0 if mode == "experiment" else dev.loss_number) if loss_number is None else float(loss_number)  # the experiments had no loss
    if rule not in LOSS_RULES:
        raise ValueError(f"Unknown loss rule {rule!r}; known: {', '.join(LOSS_RULES)}.")
    if net.coded and number > 0 and weights is None:
        raise ValueError(f"{net.prefix}: a bed-coded copy has no graph (two nodes of its own per piece), so it has no strands to lose; give the network as its design wrote it.")
    forms: dict[str, np.ndarray | None] = {"all": None}
    if weights is not None:
        for key, value in weights.items():
            value = np.asarray(value, dtype=float)
            if value.shape != (len(segments),) or not np.isfinite(value).all() or value.min() < 0 or value.max() > 1:
                raise ValueError(f"weights[{key!r}] must give one number from 0 to 1 per segment.")
            forms[key] = value
    else:
        forms["loss"] = LOSS_RULES[rule](u, number) if number > 0 else None
    if flow:
        forms["flow"] = flow_weight(segments, dev.interscan_ms)

    f_um = dev.fine_um
    n = dev.pixels * FINE + 2 * MARGIN
    half = dev.field_mm / 2.0
    ax, bx = (x[a] - centre[0] + half) * 1000.0 / f_um + MARGIN, (x[b] - centre[0] + half) * 1000.0 / f_um + MARGIN
    ay, by = (half - (y[a] - centre[1])) * 1000.0 / f_um + MARGIN, (half - (y[b] - centre[1])) * 1000.0 / f_um + MARGIN
    radius_um = segments["radius"].to_numpy(float) * 1000.0
    kind = segments["kind"].to_numpy()
    bed = segments["bed"].to_numpy()
    r_fine = radius_um / f_um
    near = (np.maximum(ax, bx) + r_fine + 2 > 0) & (np.minimum(ax, bx) - r_fine - 2 < n) & (np.maximum(ay, by) + r_fine + 2 > 0) & (np.minimum(ay, by) - r_fine - 2 < n)
    near &= np.isfinite(ax + ay + bx + by + za + zb)
    index = np.nonzero(near)[0]
    weighted = [(key, value) for key, value in forms.items() if value is not None]
    ranges = _cell_ranges(dev)
    parts = [ranges["superficial"], ranges["deep"]]
    label_form = next((key for key, _ in weighted if key != "flow"), None)
    kept = np.ones(len(index), dtype=bool) if label_form is None else forms[label_form][index] >= 0.5
    groups = (np.where(kind[index] == CAPILLARY, 1, 0) * len(BEDS) + bed[index]).astype(int)
    dia_code = np.clip(np.round(4.0 * radius_um[index]), 1, 255).astype(np.uint8)  # lumen diameter in steps of 0.5 um
    cover, moving, looks, layer, calibre, info = _occupancy(
        ax[index], ay[index], za[index], bx[index], by[index], zb[index], radius_um[index], f_um, n,
        [value[index] for _, value in weighted], mode == "judging",
        groups if label_layers else None, parts, kept, dia_code,
    )  # fmt: skip
    t_occupancy = time.time() - start
    stacks, lumen_share, seen = _signals(cover, moving, looks, dev, dev.overlap_b if mode == "judging" else E3_OVERLAP_B)
    signals = {"all": stacks[0]}
    for j, (key, _) in enumerate(weighted):
        signals[key] = stacks[j + 1]
    for key, value in forms.items():
        if value is None and key != "all":
            signals[key] = signals["all"]
    lumen_fraction = {name: float((cover[pick].max(axis=0) > 127).mean()) for name, pick in ranges["pick"].items()}
    del cover, moving, looks
    layer_maps: dict = {}
    if label_layers:
        for s, state in enumerate(("kept", "lost")):
            for p, part in enumerate(("superficial", "deep")):
                for g in range(layer.shape[2]):
                    if layer[s, p, g].any():
                        layer_maps[(state, part, KINDS[g // len(BEDS)], g % len(BEDS))] = np.round(_block_mean(layer[s, p, g].astype(np.float32))).astype(np.uint8)
        c = calibre[:, MARGIN:-MARGIN, MARGIN:-MARGIN]
        centre4 = np.maximum(np.maximum(c[:, 1::FINE, 1::FINE], c[:, 2::FINE, 1::FINE]), np.maximum(c[:, 1::FINE, 2::FINE], c[:, 2::FINE, 2::FINE]))
        layer_maps["calibre"] = {"superficial": centre4[0] * 0.5, "deep": centre4[1] * 0.5}
        del layer, calibre
    thickness, thickness_source = _zone_thickness(net, dev, centre)
    pitch = dev.pitch_um
    z_cut = Z0_UM + DZ_UM * parts[1][0]
    z_bottom = Z0_UM + DZ_UM * (parts[1][1] + 1)
    top_of_lumen = np.minimum(za[index], zb[index]) - radius_um[index]
    bottom_of_lumen = np.maximum(za[index], zb[index]) + radius_um[index]
    pieces = {
        "row": index,
        "ax": (ax[index] - MARGIN) / FINE, "ay": (ay[index] - MARGIN) / FINE, "bx": (bx[index] - MARGIN) / FINE, "by": (by[index] - MARGIN) / FINE,
        "radius_um": radius_um[index], "kind": kind[index], "bed": bed[index], "strand": strand[index], "hash": u[index],
        "in_superficial": top_of_lumen < z_cut, "in_deep": (bottom_of_lumen >= z_cut) & (top_of_lumen < z_bottom),
        "weight": {key: (np.ones(len(index)) if value is None else value[index]) for key, value in forms.items()},
    }  # fmt: skip
    counts = {
        "segments": int(len(segments)), "segments_near_the_field": int(len(index)), **info,
        "capillary_strands": int(len(np.unique(strand[strand >= 0]))),
        "capillary_pieces_under_half_weight": {key: int(((value < 0.5) & (kind == CAPILLARY)).sum()) for key, value in forms.items() if value is not None},
        "lumen_area_fraction": lumen_fraction, "bed_coding": coding, "noise_thickness_from": thickness_source,
        "network_reaches_mm": have, "grid_reaches_mm": reach, "loss_rule": rule, "loss_number": number,
        "pitch_um": pitch,
    }  # fmt: skip
    if have + 1e-9 < reach:
        counts["note"] = f"the network ends {1000 * (reach - have):.0f} um inside the fine grid: the rim of the picture lacks vessels"
    seconds = {"occupancy": round(t_occupancy, 2), "beam_and_law": round(time.time() - start - t_occupancy, 2)}
    return Scene(dev, mode, name or Path(net.prefix).name, meta, centre, signals, lumen_share, seen, thickness, pieces, layer_maps, counts, seconds)


# ----------------------------------------------------------------------------- acquisition


@dataclass
class Shot:
    device: Device
    form: str
    seed: int
    mode: str
    images: dict  # slab -> uint8 picture
    linear: dict  # slab -> float32 in units of V, before the white of the display
    clean: dict  # slab -> float32 noise-free signal of the slab (signal units; wide vessel = 1), smoothed
    expected: dict  # slab -> float32 expected speckled signal (signal units, with the flow gain of the slab), smoothed
    threshold: dict  # slab -> float32 level (signal units) that the static noise stays below in 97.5 % of draws
    record: dict


def _normal_field(shape: tuple, rho: float, rng: np.random.Generator, fast_axis: int, stationary: bool = False) -> np.ndarray:
    """Standard normal per cell and A-scan, AR(1) along the fast axis. As E3 draws it (the series starts at
    sqrt(1 - rho^2) e_0 and the field is divided by its standard deviation) or, `stationary`, as the final
    text of 3.7 has it (z_0 = e_0, nothing divided)."""
    zf = rng.standard_normal(shape).astype(np.float32)
    if rho > 0:
        if stationary:
            first = [slice(None)] * zf.ndim
            first[fast_axis] = slice(0, 1)
            zf[tuple(first)] /= np.float32(np.sqrt(1.0 - rho * rho))
        zf = lfilter([np.sqrt(1.0 - rho * rho)], [1.0, -rho], zf, axis=fast_axis).astype(np.float32)
        if not stationary:
            zf /= zf.std()
    return zf


def _speckle(shape: tuple, cv: float, rho: float, rng: np.random.Generator, fast_axis: int) -> np.ndarray:
    """Log-normal speckle of mean 1 per cell and A-scan, AR(1) along the fast axis (copy of E3)."""
    zf = _normal_field(shape, rho, rng, fast_axis)
    sd = np.sqrt(np.log(1.0 + cv * cv))
    return np.exp(sd * zf - 0.5 * sd * sd)


def _laplace_quantile(u: np.ndarray) -> np.ndarray:
    return np.where(u >= 0.5, -np.log(2.0 * (1.0 - u)), np.log(2.0 * u))


def _noise_cells(noise: Noise, thickness: np.ndarray) -> np.ndarray:
    return noise.cells_min + noise.cells_per_um * thickness


def _noise_level(noise: Noise, cells: np.ndarray, u: np.ndarray | float) -> np.ndarray:
    """max(0, offset + scale Q(u^(1 / K))) in units of V: the largest of K values of the family."""
    k = np.maximum(np.asarray(cells, dtype=float), 1e-3)
    p = np.asarray(u, dtype=float) ** (1.0 / k)
    x = _laplace_quantile(p) if noise.family == "laplace" else ndtri(np.clip(p, 1e-300, 1.0 - 1e-16))
    return np.maximum(0.0, noise.offset + noise.scale * x)


def _noise_field(noise: Noise, thickness: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """Static noise of one zone on the A-scan grid, in units of V (specification 3.9)."""
    z = rng.standard_normal(thickness.shape)
    slow = noise.corr_px if noise.corr_slow_px is None else noise.corr_slow_px
    if noise.corr_px > 0 or slow > 0:
        z = ndi.gaussian_filter(z, (slow, noise.corr_px), mode="wrap")
        z /= z.std()
    u = np.clip(ndtr(z), 1e-9, 1.0 - 1e-9)
    return _noise_level(noise, _noise_cells(noise, thickness), u)


def _jpeg(grey: np.ndarray, quality: int) -> np.ndarray:
    buffer = io.BytesIO()
    Image.fromarray(grey).convert("RGB").save(buffer, "JPEG", quality=quality)
    buffer.seek(0)
    return np.asarray(Image.open(buffer).convert("L"))


def _project_experiment(scene: Scene, form: str, seed: int, speckle: bool) -> dict:
    """E3 / E6: speckle per touched cell and their exponential noise before the maximum over the cells
    of each slab; mean of the volumes. Returns F (speckled) and C (noise-free)."""
    ranges = _cell_ranges(scene.device)
    p = scene.device.pixels
    out = {key: {name: np.zeros((p, p), dtype=np.float64) for name in SLABS} for key in ("F", "C")}
    out["T"] = np.zeros((p, p), dtype=np.float64)
    sig = scene.signals[form]
    for volume, s in enumerate(sig):
        rng = np.random.default_rng([seed, volume])
        fast_axis = 2 if volume == 0 else 1
        value = s * _speckle(s.shape, E3_SPECKLE_CV, E3_SPECKLE_RHO, rng, fast_axis) if speckle else s.copy()
        value = np.maximum(value, E3_NOISE_SCALE * rng.exponential(size=s.shape).astype(np.float32))
        for name, pick in ranges["pick"].items():
            out["F"][name] += value[pick].max(axis=0) / len(sig)
            out["C"][name] += s[pick].max(axis=0) / len(sig)
    return out


def _seen_looks(scene: Scene) -> list[np.ndarray]:
    """n of 3.7 per volume: the looks of every cell that the A-scan sees, the first `looks_max` looks of
    blood counted from the top (port of chain2.seen_looks). The same for every form and seed."""
    if "seen" not in scene.cache:
        limit = scene.device.looks_max
        out = []
        for share, look in zip(scene.lumen_share, scene.looks):
            blood = share.astype(np.float64) * look
            above = np.cumsum(blood, axis=0) - blood
            if np.isfinite(limit):
                part = np.clip((limit - above) / np.maximum(blood, 1e-9), 0.0, 1.0)
                part = np.where(blood > 0, part, (above < limit).astype(float))
            else:
                part = np.ones_like(blood)
            out.append((look * part).astype(np.float32))
        scene.cache["seen"] = out
    return scene.cache["seen"]


def _looks_speckle(scene: Scene, seed: int, stream: int, cv: float) -> list[np.ndarray]:
    """xi of 3.7 per volume: the largest of n log-normal looks of mean 1 in every cell (n may be fractional),
    AR(1) along the fast axis. stream 0: the flow; 7: the tail (as chain2 has them). Kept for the last seed."""
    pairs = scene.device.speckle_pairs
    key = ("speckle", seed, stream, cv, pairs)
    if key not in scene.cache:
        for old in [k for k in scene.cache if k[0] == "speckle" and (k[1] != seed or k[3] != cv)]:
            scene.cache.pop(old)
        dev = scene.device
        sd = np.sqrt(np.log(1.0 + cv * cv)) if cv > 0 else 0.0
        out = []
        for volume, n in enumerate(_seen_looks(scene)):
            rng = np.random.default_rng([seed, volume] if stream == 0 else [seed, volume, stream])
            fast_axis = 2 if volume == 0 else 1
            if cv <= 0:
                out.append(np.ones(n.shape, dtype=np.float32))
                continue
            zf = _normal_field(n.shape, dev.speckle_corr, rng, fast_axis, stationary=True).astype(np.float64)
            if pairs > 0:  # the largest of n looks of the estimate's law: its quantile at N(z)^(1/n)
                xi = np.ones(n.shape, dtype=np.float32)
                seen = n > 0
                u = np.clip(ndtr(zf[seen]), 1e-300, 1.0)
                xi[seen] = look_law(cv, pairs).quantile(u ** (1.0 / n[seen].astype(np.float64)))
                out.append(xi)
                continue
            fractional = (n > 0) & (np.abs(n - 1.0) > 1e-6)
            if fractional.any():
                u = np.clip(ndtr(zf[fractional]), 1e-300, 1.0)
                zf[fractional] = ndtri(np.clip(u ** (1.0 / n[fractional].astype(np.float64)), 1e-300, 1.0 - 1e-16))
            out.append(np.exp(sd * zf - 0.5 * sd * sd).astype(np.float32))
        scene.cache[key] = out
    return scene.cache[key]


def _project(scene: Scene, form: str, seed: int, cv: float, tails: bool) -> dict:
    """The final chain (3.7, 3.8): speckle by the looks that the A-scan sees, before the maximum over the
    cells of each slab; mean of the volumes. Returns F (speckled), C (noise-free) and T (the speckled
    projection of what lies above the deep slab, from a second speckle). Port of chain2.project_looks."""
    dev = scene.device
    ranges = _cell_ranges(dev)
    p = dev.pixels
    out = {key: {name: np.zeros((p, p), dtype=np.float64) for name in SLABS} for key in ("F", "C")}
    out["T"] = np.zeros((p, p), dtype=np.float64)
    sig = scene.signals[form]
    seen = _seen_looks(scene)
    speckle = _looks_speckle(scene, seed, 0, cv)
    second = _looks_speckle(scene, seed, 7, cv) if tails else None
    above = slice(0, ranges["deep"][0])
    for volume, s in enumerate(sig):
        clean = np.where(seen[volume] > 0, s.astype(np.float64), 0.0)
        value = clean * speckle[volume]
        for name, pick in ranges["pick"].items():
            out["F"][name] += value[pick].max(axis=0) / len(sig)
            out["C"][name] += clean[pick].max(axis=0) / len(sig)
        if tails:
            out["T"] += (clean[above] * second[volume][above]).max(axis=0) / len(sig)
    return out


def _expected(scene: Scene, form: str) -> dict:
    """Expected speckled signal of every slab (signal units, before smoothing), as 6.4 of the specification
    has it: the largest noise-free cell that the A-scan sees times the gain of the largest of the looks
    seen in the slab; "above": the same for the cells above the deep slab (what the tail is a share of).
    No random number: the same for every seed. Experiment mode: looks are cells."""
    key = ("expected", form)
    if key not in scene.cache:
        dev = scene.device
        ranges = _cell_ranges(dev)
        sig = scene.signals[form]
        out = {}
        picks = dict(ranges["pick"])
        if scene.mode == "judging":
            picks["above"] = np.arange(CELLS) < ranges["deep"][0]  # what casts the tail into the deep slab
        for name, pick in picks.items():
            total = 0.0
            for volume, s in enumerate(sig):
                if scene.mode == "judging":
                    n = _seen_looks(scene)[volume][pick]
                    clean = np.where(n > 0, s[pick], 0.0).max(axis=0)
                    looks = np.minimum(dev.looks_max, n.sum(axis=0))
                    total = total + clean * looks_gain(dev.speckle_cv, np.maximum(looks, 0.125), dev.speckle_pairs) / len(sig)
                else:
                    clean = s[pick].max(axis=0)
                    looks = np.clip((s[pick] >= 0.5 * np.maximum(clean, 1e-6)[None]).sum(axis=0), 1, 8)
                    total = total + clean * looks_gain(E3_SPECKLE_CV, looks.astype(float)) / len(sig)
            out[name] = total
        scene.cache[key] = out
    return scene.cache[key]


def render(
    scene: Scene,
    seed: int = 1,
    form: str = "all",
    floor: bool = True,
    tails: bool = True,
    removal: bool = True,
    speckle: bool = True,
    dev: Device | None = None,
) -> Shot:
    """One acquisition of the scene, in the mode the scene was built for. The same scene, seed, form and
    settings give the same arrays.
    form: "all" (every capillary), "loss" (after the stand-in loss) or another form of the scene.
    floor, tails, removal: judging mode only (the experiments had none of them).
    dev: the scene's device with other numbers of floor or display (the fits use it); its grid, slabs and
    core numbers must be those of the scene."""
    if form not in scene.signals:
        raise ValueError(f"The scene has no form {form!r}; it has {', '.join(scene.signals)}.")
    if int(seed) != seed or seed < 0:
        raise ValueError("A seed is a whole number from 0 up.")
    seed = int(seed)
    base = scene.device
    if dev is None:
        dev = base
    elif (dev.pixels, dev.field_mm, dev.volumes, dev.slabs, dev.overlap_b, dev.speckle_cv, dev.speckle_pairs, dev.speckle_corr, dev.looks_max) != (base.pixels, base.field_mm, base.volumes, base.slabs, base.overlap_b, base.speckle_cv, base.speckle_pairs, base.speckle_corr, base.looks_max):
        raise ValueError("render(dev=...) may change numbers of the floor and the display, not the grid, the slabs or the core of the scene.")
    start = time.time()
    experiment = scene.mode == "experiment"
    cv = (E3_SPECKLE_CV if experiment else dev.speckle_cv) if speckle else 0.0
    gain_v = plateau_gain(E3_SPECKLE_CV, 8.0) if experiment else plateau_gain(dev.speckle_cv, dev.looks_max, dev.speckle_pairs)
    key = ("projection", form, seed, bool(speckle), bool(tails))
    if key not in scene.cache:
        old = [k for k in scene.cache if k[0] == "projection"]
        if len(old) >= 6:
            scene.cache.pop(old[0])
        scene.cache[key] = _project_experiment(scene, form, seed, speckle) if experiment else _project(scene, form, seed, cv, tails)
    proj = scene.cache[key]
    smooth = lambda v: ndi.gaussian_filter(v, dev.smooth_px, mode="nearest")  # noqa: E731
    flow = {name: smooth(v) for name, v in proj["F"].items()}
    clean = {name: smooth(v).astype(np.float32) for name, v in proj["C"].items()}
    raw_expected = {name: smooth(v) for name, v in _expected(scene, form).items()}
    expected = {name: (raw_expected[name] * (1.0 if experiment else dev.gain[name])).astype(np.float32) for name in SLABS}
    record: dict = {"device": dev.name, "scene": scene.name, "form": form, "seed": seed, "mode": scene.mode, "plateau_gain": gain_v}
    threshold: dict = {}
    if experiment:
        shown = dict(flow)
        shown["deep"] = shown["deep"] * dev.e_deep_gain
        if dev.e_local[0] > 0:
            shown = {name: np.maximum(v - dev.e_local[0] * ndi.gaussian_filter(v, dev.e_local[1], mode="nearest"), 0.0) for name, v in shown.items()}
        if dev.e_ceiling_at > 0:
            white = float(np.percentile(shown["superficial"], dev.e_ceiling_at)) * 255.0 / dev.e_p99_grey
            images = {name: np.clip(np.round(255.0 * v / white), 0, dev.e_p99_grey + 1).astype(np.uint8) for name, v in shown.items()}
        else:
            white = float(np.percentile(shown["superficial"], 99.0)) * 255.0 / dev.e_p99_grey
            images = {name: np.clip(np.round(255.0 * v / white), 0, 255).astype(np.uint8) for name, v in shown.items()}
        if dev.e_jpeg:
            images = {name: _jpeg(img, dev.e_jpeg) for name, img in images.items()}
        linear = {name: (v / gain_v).astype(np.float32) for name, v in shown.items()}
        record["white_linear"] = white
    else:
        p = dev.pixels
        zero = np.zeros((p, p))
        noise = {"inner": zero, "outer": zero}
        level = {"inner": zero, "outer": zero}
        if floor:
            for index, (zone, spec) in enumerate((("inner", dev.noise_inner), ("outer", dev.noise_outer))):
                if spec is None:
                    continue
                noise[zone] = gain_v * _noise_field(spec, scene.thickness[zone], np.random.default_rng([seed, 200 + index]))
                level[zone] = gain_v * _noise_level(spec, _noise_cells(spec, scene.thickness[zone]), VISIBLE_QUANTILE)
        tail = dev.tail_weight * smooth(proj["T"]) if tails else zero
        rho = dev.removal_residue if removal else 1.0
        keep = rho if dev.removal_keep is None else dev.removal_keep
        kept = np.where(flow["deep"] > keep * tail, flow["deep"], 0.0) if removal else flow["deep"]
        composed = {
            "superficial": np.maximum(dev.gain["superficial"] * flow["superficial"], noise["inner"]),
            "deep": np.maximum(np.maximum(dev.gain["deep"] * kept, rho * tail), noise["outer"]),
            "all": np.maximum(dev.gain["all"] * flow["all"], np.maximum(noise["inner"], noise["outer"])),
        }
        linear = {name: (v / gain_v) for name, v in composed.items()}
        if dev.row_offset_removal > 0:
            for name, v in linear.items():
                means = v.mean(axis=1)
                trend = ndi.gaussian_filter1d(means, 15.0, mode="nearest")
                linear[name] = np.maximum(v - dev.row_offset_removal * (means - trend)[:, None], 0.0)
        if dev.local_background[0] > 0:
            amount, sigma_px = dev.local_background[0], dev.local_background[1] / dev.pitch_um
            linear = {name: np.maximum(v - amount * ndi.gaussian_filter(v, sigma_px, mode="nearest"), 0.0) for name, v in linear.items()}
        if dev.white is None:
            white = float(np.percentile(linear["superficial"], dev.white_at[0])) * 255.0 / dev.white_at[1]
        else:
            white = dev.white
        images = {}
        for name, v in linear.items():
            shade = np.clip(v / white, 0.0, 1.0)
            if dev.levels < 256:
                shade = np.round(shade * (dev.levels - 1)) / (dev.levels - 1)
            grey = np.round(255.0 * shade).astype(np.uint8)
            images[name] = _jpeg(grey, dev.jpeg) if dev.jpeg else grey
        linear = {name: v.astype(np.float32) for name, v in linear.items()}
        # 6.4: a ridge is visible if its expected value (with the flow gain) reaches the level that the static
        # noise stays below in 97.5 % of the draws, at least one grey level; in the deep slab the expected
        # value itself must also exceed what the removal leaves of the expected tail.
        one_grey = gain_v * white / 255.0
        left = dev.gain["deep"] * rho * dev.tail_weight * raw_expected["above"] if (tails and removal) else 0.0
        threshold = {
            "superficial": np.maximum(level["inner"], one_grey).astype(np.float32),
            "deep": np.maximum(np.maximum(level["outer"], left), one_grey).astype(np.float32),
            "all": np.maximum(np.maximum(level["inner"], level["outer"]), one_grey).astype(np.float32),
        }
        record.update({"white_v": white, "floor": floor, "tails": tails, "removal": removal, "loss_rule": scene.counts["loss_rule"], "loss_number": scene.counts["loss_number"] if form == "loss" else 0.0})
        record["replica_left_share"] = float(((rho * tail > np.maximum(dev.gain["deep"] * kept, noise["outer"])) & (tail > 0)).mean()) if tails else 0.0
    record["seconds"] = round(time.time() - start, 2)
    return Shot(dev, form, seed, scene.mode, images, linear, clean, expected, threshold, record)


# ----------------------------------------------------------------------------- labels


def _split(ax, ay, bx, by, longest: float = 2.0, *extra: np.ndarray) -> tuple:
    """Pieces longer than `longest` pixels cut into equal parts (arrays of `extra` repeated with them)."""
    parts = np.maximum(np.ceil(np.hypot(bx - ax, by - ay) / longest).astype(int), 1)
    if len(ax) == 0 or parts.max() == 1:
        return (ax, ay, bx, by, *extra)
    index = np.repeat(np.arange(len(ax)), parts)
    step = np.arange(len(index)) - np.repeat(np.cumsum(parts) - parts, parts)
    t0, t1 = step / parts[index], (step + 1) / parts[index]
    dx, dy = (bx - ax)[index], (by - ay)[index]
    return (ax[index] + t0 * dx, ay[index] + t0 * dy, ax[index] + t1 * dx, ay[index] + t1 * dy, *(e[index] for e in extra))


def _draw_lines(ax, ay, bx, by, pixels: int) -> np.ndarray:
    """Pixels that hold the points of the straight pieces at steps of a quarter pixel."""
    out = np.zeros((pixels, pixels), dtype=bool)
    if len(ax) == 0:
        return out
    ax, ay, bx, by = _split(ax, ay, bx, by)
    steps = int(np.ceil(np.hypot(bx - ax, by - ay).max() * 4.0)) + 1
    t = np.linspace(0.0, 1.0, steps + 1)[None, :]
    col = np.floor(ax[:, None] + t * (bx - ax)[:, None]).astype(int)
    row = np.floor(ay[:, None] + t * (by - ay)[:, None]).astype(int)
    ok = (row >= 0) & (row < pixels) & (col >= 0) & (col < pixels)
    out[row[ok], col[ok]] = True
    return out


def _thin(mask: np.ndarray) -> np.ndarray:
    from skimage.morphology import skeletonize

    return skeletonize(mask) if mask.any() else mask


def _strokes(ax, ay, bx, by, half_width: np.ndarray, pixels: int) -> np.ndarray:
    """Pixels whose centre lies within half_width (pixels) of a straight piece."""
    out = np.zeros((pixels, pixels), dtype=bool)
    if len(ax) == 0:
        return out
    ax, ay, bx, by, half_width = _split(ax, ay, bx, by, 2.0, half_width)
    reach = int(np.ceil(half_width.max() + np.hypot(bx - ax, by - ay).max() / 2.0)) + 1
    offsets = np.arange(-reach, reach + 1)
    chunk = max(1000, int(4e6 / (2 * reach + 1) ** 2))
    for start in range(0, len(ax), chunk):
        sl = slice(start, start + chunk)
        mx, my = 0.5 * (ax[sl] + bx[sl]), 0.5 * (ay[sl] + by[sl])
        col = np.floor(mx).astype(int)[:, None, None] + offsets[None, None, :]
        row = np.floor(my).astype(int)[:, None, None] + offsets[None, :, None]
        qx, qy = col + 0.5 - ax[sl][:, None, None], row + 0.5 - ay[sl][:, None, None]
        dx, dy = (bx[sl] - ax[sl])[:, None, None], (by[sl] - ay[sl])[:, None, None]
        l2 = dx * dx + dy * dy
        t = np.clip((qx * dx + qy * dy) / np.maximum(l2, 1e-12), 0.0, 1.0)
        near = np.hypot(qx - t * dx, qy - t * dy) <= half_width[sl][:, None, None]
        near &= (row >= 0) & (row < pixels) & (col >= 0) & (col < pixels)
        rows = np.broadcast_to(row, near.shape)[near]
        cols = np.broadcast_to(col, near.shape)[near]
        out[rows, cols] = True
    return out


def _bilinear(image: np.ndarray, col: np.ndarray, row: np.ndarray) -> np.ndarray:
    """Value of a picture-grid map at continuous pixel coordinates (pixel j covers [j, j + 1))."""
    return ndi.map_coordinates(image, [row - 0.5, col - 0.5], order=1, mode="nearest")


def labels(scene: Scene, shot: Shot) -> dict[str, np.ndarray]:
    """What the picture of `shot` shows, on its grid (row 0 superior, column 0 at the smallest x).

    Geometry of the vessels in a slab (the same for both forms of a scene; a vessel is in a slab if its
    lumen reaches a depth cell of the slab):
    lumen_<slab>                         float32  share of the pixel over lumen (slabs superficial, deep, all)
    lumen_<slab>_<kind>_bed<n>           float32  the same by kind (large: kind 1 or 2 of the network; capillary: kind 3)
                                                  and bed (0 nerve fibre layer, 1 superficial, 2 intermediate, 3 deep,
                                                  4 between beds), slabs superficial and deep; only where there is any
    centreline_<slab>                    bool     one-pixel centre lines
    centreline_<slab>_<kind>_bed<n>      bool     the same by kind and bed
    calibre_<slab>                       float32  lumen diameter (um) of the widest vessel over the pixel centre, 0 outside
    What this form of the picture shows of them:
    lost_<slab>                          float32  lumen of the capillaries to which the loss leaves less than half their signal
    noise_free_<slab>                    float32  noise-free signal of the slab after the loss (a wide vessel = 1), smoothed
    visible_<slab>                       bool     centre lines of the pieces whose own expected ridge (their weight times the
                                                  expected speckled signal of the slab at their place) stands above the level
                                                  that the static noise there stays below in 97.5 % of the draws (in the deep
                                                  slab also above the residue of the tail there)
    traced_superficial                   bool     every visible vessel of the superficial slab as a person would trace it:
                                                  pixels whose centre lies within half the stroke of the hand tracings of
                                                  Giarratano et al. (TRACE_STROKE_PX), or within the lumen, of a visible piece
    zone_outline                         bool     inside the outline of the avascular zone that the network declares
    """
    dev, pieces = shot.device, scene.pieces
    p = dev.pixels
    form = shot.form
    weight = pieces["weight"][form]
    label_form = next((key for key in pieces["weight"] if key not in ("all", "flow")), None)
    out: dict[str, np.ndarray] = {}
    part_lumen: dict = {}
    for part in ("superficial", "deep"):
        total = np.zeros((p, p), dtype=np.float32)
        lost = np.zeros((p, p), dtype=np.float32)
        for kind in KINDS:
            for bed in BEDS:
                value = np.zeros((p, p), dtype=np.float32)
                for state in ("kept", "lost"):
                    layer = scene.layer_maps.get((state, part, kind, bed))
                    if layer is not None:
                        value = np.maximum(value, layer.astype(np.float32) / 255.0)
                        if state == "lost" and form == label_form:
                            lost = np.maximum(lost, layer.astype(np.float32) / 255.0)
                if value.any():
                    out[f"lumen_{part}_{kind}_bed{bed}"] = value
                    total = np.maximum(total, value)
        part_lumen[part] = total
        out[f"lumen_{part}"] = total
        out[f"lost_{part}"] = lost
    out["lumen_all"] = np.maximum(part_lumen["superficial"], part_lumen["deep"])
    out["lost_all"] = np.maximum(out["lost_superficial"], out["lost_deep"])
    cal = scene.layer_maps.get("calibre")
    if cal is not None:
        out["calibre_superficial"], out["calibre_deep"] = cal["superficial"].astype(np.float32), cal["deep"].astype(np.float32)
        out["calibre_all"] = np.maximum(out["calibre_superficial"], out["calibre_deep"])
    ax, ay, bx, by = pieces["ax"], pieces["ay"], pieces["bx"], pieces["by"]
    large = pieces["kind"] != CAPILLARY
    mid_col, mid_row = 0.5 * (ax + bx), 0.5 * (ay + by)
    inside = (mid_col > -2) & (mid_col < p + 2) & (mid_row > -2) & (mid_row < p + 2)
    centre: dict = {}
    for part, member in (("superficial", pieces["in_superficial"]), ("deep", pieces["in_deep"])):
        lines = np.zeros((p, p), dtype=bool)
        for kind, of_kind in (("large", large), ("capillary", ~large)):
            for bed in BEDS:
                pick = member & of_kind & (pieces["bed"] == bed) & inside
                if not pick.any():
                    continue
                one = _thin(_draw_lines(ax[pick], ay[pick], bx[pick], by[pick], p))
                out[f"centreline_{part}_{kind}_bed{bed}"] = one
                lines |= one
        centre[part] = lines
        out[f"centreline_{part}"] = lines
    out["centreline_all"] = centre["superficial"] | centre["deep"]
    for slab in SLABS:
        out[f"noise_free_{slab}"] = shot.clean[slab]
    if shot.threshold:
        full = _expected(scene, "all")
        for slab, member in (("superficial", pieces["in_superficial"]), ("deep", pieces["in_deep"]), ("all", pieces["in_superficial"] | pieces["in_deep"])):
            pick = member & inside & (weight > 0)
            alone = ndi.gaussian_filter(full[slab], dev.smooth_px, mode="nearest") * dev.gain[slab]
            ridge = weight[pick] * _bilinear(alone, mid_col[pick], mid_row[pick])
            level = _bilinear(shot.threshold[slab], mid_col[pick], mid_row[pick])
            seen = np.zeros(len(ax), dtype=bool)
            seen[np.nonzero(pick)[0][ridge >= level]] = True
            out[f"visible_{slab}"] = _thin(_draw_lines(ax[seen], ay[seen], bx[seen], by[seen], p))
            if slab == "superficial":
                half_width = np.maximum(TRACE_STROKE_PX / 2.0, pieces["radius_um"][seen] / dev.pitch_um)
                out["traced_superficial"] = _strokes(ax[seen], ay[seen], bx[seen], by[seen], half_width, p)
    outline = np.array(scene.meta.get("avascular_zone_outline_mm", []), dtype=float)
    zone = np.zeros((p, p), dtype=bool)
    if outline.ndim == 2 and len(outline) >= 3:
        from matplotlib.path import Path as Polygon

        pitch = dev.pitch_um / 1000.0
        x = scene.centre[0] - dev.field_mm / 2 + (np.arange(p) + 0.5) * pitch
        y = scene.centre[1] + dev.field_mm / 2 - (np.arange(p) + 0.5) * pitch
        gx, gy = np.meshgrid(x, y)
        zone = Polygon(outline).contains_points(np.column_stack([gx.ravel(), gy.ravel()])).reshape(p, p)
    out["zone_outline"] = zone
    return out


def registration(label: np.ndarray, picture: np.ndarray, reach: int = 3) -> dict:
    """Where a label sits on a picture: correlation of the two under whole-pixel shifts of the label by
    -reach to reach in both axes, and the place of the peak refined by a parabola through three points.
    (dx, dy) is the shift of the label, in pixels, at which it fits the picture best; (0, 0) is registered."""
    a = np.asarray(label, dtype=float)
    b = np.asarray(picture, dtype=float)
    table = np.zeros((2 * reach + 1, 2 * reach + 1))
    core = (slice(reach, -reach), slice(reach, -reach))
    bb = b[core] - b[core].mean()
    for i, dy in enumerate(range(-reach, reach + 1)):
        for j, dx in enumerate(range(-reach, reach + 1)):
            aa = np.roll(a, (dy, dx), axis=(0, 1))[core]
            aa = aa - aa.mean()
            denominator = np.sqrt((aa * aa).sum() * (bb * bb).sum())
            table[i, j] = float((aa * bb).sum() / denominator) if denominator > 0 else 0.0
    i, j = np.unravel_index(int(np.argmax(table)), table.shape)

    def refine(values: np.ndarray, k: int) -> float:
        if k <= 0 or k >= len(values) - 1:
            return 0.0
        bend = values[k - 1] - 2.0 * values[k] + values[k + 1]
        return float(0.5 * (values[k - 1] - values[k + 1]) / bend) if bend != 0 else 0.0

    return {"dx": float(j - reach + refine(table[i], j)), "dy": float(i - reach + refine(table[:, j], i)), "peak": float(table[i, j]), "at_zero": float(table[reach, reach])}


# ----------------------------------------------------------------------------- command line


def save(shot: Shot, out_dir: str | Path, name: str, label_arrays: dict | None = None) -> list[Path]:
    """NAME__DEVICE__FORM__sSEED__SLAB.png, NAME__DEVICE__FORM__sSEED__labels.npz and ...__record.json."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = f"{name}__{shot.device.name}__{shot.form}__s{shot.seed}"
    written = []
    for slab, img in shot.images.items():
        path = out_dir / f"{stem}__{slab}.png"
        Image.fromarray(img).save(path)
        written.append(path)
    if label_arrays is not None:
        path = out_dir / f"{stem}__labels.npz"
        np.savez_compressed(path, **label_arrays)
        written.append(path)
    path = out_dir / f"{stem}__record.json"
    path.write_text(json.dumps(shot.record, indent=1, default=float) + "\n")
    written.append(path)
    return written


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Render a network in the exchange format as a device shows it.")
    parser.add_argument("prefix", help="PREFIX of PREFIX_nodes.parquet, PREFIX_segments.parquet, PREFIX.json, PREFIX_layers.npz")
    parser.add_argument("device", choices=sorted(DEVICES))
    parser.add_argument("out_dir")
    parser.add_argument("--seed", type=int, default=1, help="noise seed (a fixed seed gives a fixed picture)")
    parser.add_argument("--forms", default="all,loss", help="all: every capillary; loss: after the stand-in loss")
    parser.add_argument("--name", default=None, help="first part of the file names (default: the last part of PREFIX)")
    parser.add_argument("--no-labels", action="store_true")
    args = parser.parse_args(argv)
    net = load_network(args.prefix)
    scene = build_scene(net, args.device, label_layers=not args.no_labels)
    name = args.name or Path(args.prefix).name
    for form in args.forms.split(","):
        shot = render(scene, args.seed, form)
        written = save(shot, args.out_dir, name, None if args.no_labels else labels(scene, shot))
        print(f"{name} {args.device} {form} seed {args.seed}: {len(written)} files in {args.out_dir} ({shot.record['seconds']} s)")
    print(json.dumps({"scene_seconds": scene.seconds, "segments_drawn": scene.counts["drawn"], "loss_number": scene.counts["loss_number"]}))


if __name__ == "__main__":
    main(sys.argv[1:])
