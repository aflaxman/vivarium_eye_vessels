"""Prototype of the OCTA instrument model, design "physics": a thin volume.

A network in the interchange format (nodes with depth below the inner limiting membrane,
segments with lumen radius, kind, bed, flow, speed) and a layer model go in; en face pictures
of slabs and their labels come out. The network is never changed.

The chain (design.md has the equations):

 1. lumen        every segment becomes lumen fill in depth bins of 5 um on a fine lateral canvas
 2. beam         each bin is blurred with the lateral beam (and the scan along the fast axis)
                 and read at the A-scan positions of each B-scan, displaced by eye motion
 3. gate         the axial resolution of the angiogram acts across the bins
 4. signal       share of the voxel's light that decorrelates: the overlap law of Su 2016 with
                 the flow response, plus static tissue lit through moving blood above (replica)
 5. noise        speckle on flow, noise voxels of static tissue whose share follows the signal
                 strength and the reflectance of the layer, noise common to a B-scan
 6. projection   maximum or mean over the bins of a slab; removal of projections on the volume
 7. merge        mean of the x-fast and the y-fast volume where the device merges
 8. export       resampling, smoothing, local background, display curve, 8 bit

Everything random comes from numpy generators seeded with (seed, stream), so the same network,
preset, strengths and seed give the same pictures.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field, replace

import numpy as np
import pandas as pd
from scipy import ndimage
from scipy.special import ndtr

ARTERY, VEIN, CAPILLARY = 1, 2, 3
BIN_UM = 5.0
TOP_UM = -45.0  # the volume starts above the inner limiting membrane: wide vessels bulge
INNER_BOTTOM_UM = 205.0
S_REFERENCE = 1067.0  # log reflectance of the device of Gao 2016 at the avascular zone, 800 per decade


@dataclass(frozen=True)
class Preset:
    """One device and scan pattern. Sources of the values: design.md, table of parameters."""

    name: str
    field_mm: float
    a_scans: int
    b_scans: int
    repeats: int
    interscan_ms: float
    volumes: int  # 2: an x-fast and a y-fast volume are merged
    beam_fwhm_um: float
    axial_fwhm_um: float
    scan_duty: float  # the beam moves this share of a pitch during one A-scan
    overlap_b: float  # B of the overlap law
    alpha_per_ms: float  # decay rate of the capillary signal at the reference speed
    reference_speed_mm_s: float
    tail_length_um: float  # blood path after which light is decorrelated to 1 - 1/e
    blood_attenuation: float  # loss of log reflectance per um of blood above (800 = one decade)
    penetration_um: float  # depth of blood beyond which a lumen returns no usable signal
    looks: float  # independent looks of one voxel's flow estimate in one volume
    speckle_beam: float  # lateral correlation of the speckle of flow, in beam sigmas
    noise_static: float  # mean decorrelation of a noise voxel of static tissue, vessel plateau = 1
    noise_density: float  # share of the voxels of the brightest layer that are noise voxels, at the reference S
    noise_exponent: float  # the share goes as the reflectance of the layer to the minus this
    noise_zero_s: float  # signal strength at which the share is zero (it rises linearly from there)
    noise_line: float  # SD of the noise common to one B-scan, same unit
    line_gain_sd: float  # SD of the gain of one B-scan (banding along the fast axis)
    mask_level: float  # log reflectance at which half of the voxels pass the reflectance mask
    mask_width: float
    flow_mask_level: float  # log reflectance at which half of the flow voxels are lost (shadows, defocus)
    signal_coupling: float  # 0: ratio algorithm; 1: difference algorithm (flow scales with amplitude)
    projection: str  # "max" or "mean"
    removal: str  # device's own removal for deeper slabs: "residual", "resolved", "subtract" or "none"
    removal_residual: float  # share of the replica that the device's removal leaves ("residual")
    removal_gain: float  # threshold factor of "resolved", scale of "subtract"
    slabs: dict
    export_px: int
    export_smooth_px: float
    local_background: tuple[float, float]  # weight and sigma (um) of a subtracted local mean; (0, 0) = none
    display_lo: float
    display_hi: float
    display_gamma: float
    lines_per_volume: float  # residual lines that the eye moved during, per volume
    line_strength: tuple[float, float]  # range of the share of a line's light that motion decorrelates
    displacement_um: float  # largest residual offset of a group of lines
    blink_rate: float  # per volume
    signal_sd: float  # SD of the scan's signal strength, same unit as S


# Slab rules: (upper boundary, offset um), (lower boundary, offset um).
ANGIOVUE_SLABS = {
    "superficial": (("ILM", 0.0), ("IPL_INL", -9.0)),
    "deep_complex": (("IPL_INL", -9.0), ("OPL_ONL", 9.0)),
    "intermediate": (("IPL_INL", -9.0), ("INL_OPL", 6.0)),
    "deep": (("INL_OPL", 6.0), ("OPL_ONL", 9.0)),
    "all": (("ILM", 0.0), ("OPL_ONL", 9.0)),
    "retina": (("ILM", 0.0), ("EZ", -10.0)),
}
TRITON_SLABS = {
    "superficial": (("ILM", 2.6), ("IPL_INL", 15.6)),
    "deep_complex": (("IPL_INL", 15.6), ("IPL_INL", 70.2)),
    "all": (("ILM", 2.6), ("IPL_INL", 70.2)),
    "retina": (("ILM", 0.0), ("EZ", -10.0)),
}
ZEISS_SLABS = {
    "superficial": (("ILM", 0.0), ("ZEISS_IPL", 0.0)),
    "deep_complex": (("ZEISS_IPL", 0.0), ("ZEISS_OPL", 0.0)),
    "all": (("ILM", 0.0), ("ZEISS_OPL", 0.0)),
    "retina": (("ILM", 0.0), ("BM", -41.0)),
}
# The stand-in networks have no layers; the task fixes their slabs at 91 and 136 um: written as
# offsets (-9 um, +6 um) from two surfaces at 100 and 130 um, as devices write theirs, so that
# the slabs behave in a foveal pit as a device's do (the superficial one is empty at its centre).
STANDIN_SLABS = {
    "superficial": (("ILM", 0.0), ("STANDIN_100", -9.0)),
    "deep_complex": (("STANDIN_100", -9.0), ("OPL_ONL", 9.0)),
    "intermediate": (("STANDIN_100", -9.0), ("STANDIN_130", 6.0)),
    "deep": (("STANDIN_130", 6.0), ("OPL_ONL", 9.0)),
    "all": (("ILM", 0.0), ("OPL_ONL", 9.0)),
    "retina": (("ILM", 0.0), ("EZ", -10.0)),
}

ANGIOVUE_3MM = Preset(
    name="angiovue_3mm",
    field_mm=3.0,
    a_scans=304,
    b_scans=304,
    repeats=2,
    interscan_ms=5.0,
    volumes=2,
    beam_fwhm_um=8.6,
    axial_fwhm_um=18.0,
    scan_duty=0.85,
    overlap_b=0.26,
    alpha_per_ms=2.0,
    reference_speed_mm_s=1.3,
    tail_length_um=50.0,
    blood_attenuation=1.0,
    penetration_um=40.0,
    looks=5.5,
    speckle_beam=1.3,
    noise_static=0.27,
    noise_density=0.00015,
    noise_exponent=3.0,
    noise_zero_s=698.0,
    noise_line=0.002,
    line_gain_sd=0.015,
    mask_level=-80.0,
    mask_width=100.0,
    flow_mask_level=567.0,
    signal_coupling=0.0,
    projection="max",
    removal="residual",
    removal_residual=0.25,
    removal_gain=1.0,
    slabs=ANGIOVUE_SLABS,
    export_px=304,
    export_smooth_px=0.55,
    local_background=(0.0, 0.0),
    display_lo=0.0,
    display_hi=1.6,
    display_gamma=1.0,
    lines_per_volume=0.9,
    line_strength=(0.05, 0.3),
    displacement_um=30.0,
    blink_rate=0.01,
    signal_sd=140.0,
)
ANGIOVUE_6MM_HD = replace(ANGIOVUE_3MM, name="angiovue_6mm_hd", field_mm=6.0, a_scans=400, b_scans=400, interscan_ms=6.5, export_px=400, removal="none", lines_per_volume=0.5)
TRITON_3MM = replace(
    ANGIOVUE_3MM,
    name="triton_3mm",
    a_scans=320,
    b_scans=320,
    repeats=4,
    interscan_ms=3.7,
    volumes=1,
    beam_fwhm_um=11.8,
    axial_fwhm_um=8.0,
    scan_duty=0.6,
    overlap_b=0.75,
    looks=40.0,
    line_gain_sd=0.05,
    noise_static=0.07,
    noise_density=0.038,
    noise_exponent=0.5,
    noise_line=0.006,
    mask_level=-600.0,
    removal_residual=0.33,
    slabs=TRITON_SLABS,
    export_px=320,
    export_smooth_px=0.55,
    display_lo=0.01,
    display_hi=1.24,
    lines_per_volume=0.8,
    line_strength=(0.05, 0.35),
    displacement_um=10.0,
    blink_rate=0.05,
)
TRITON_6MM = replace(TRITON_3MM, name="triton_6mm", field_mm=6.0, lines_per_volume=1.0)
PLEX_3MM = replace(
    ANGIOVUE_3MM,
    name="plex_3mm",
    a_scans=300,
    b_scans=300,
    repeats=4,
    interscan_ms=3.5,
    volumes=1,
    beam_fwhm_um=11.8,
    axial_fwhm_um=6.3,
    scan_duty=0.6,
    overlap_b=0.6,
    looks=14.0,
    speckle_beam=2.2,
    line_gain_sd=0.1,
    noise_static=0.095,
    noise_density=0.4,
    noise_exponent=0.0,
    noise_line=0.03,
    mask_level=-600.0,
    signal_coupling=1.0,
    removal_residual=0.26,
    slabs=ZEISS_SLABS,
    export_px=300,
    export_smooth_px=0.65,
    local_background=(0.6, 60.0),
    display_hi=1.13,
    lines_per_volume=0.9,
    line_strength=(0.02, 0.15),
)
PLEX_6MM = replace(
    PLEX_3MM,
    name="plex_6mm",
    field_mm=6.0,
    a_scans=500,
    b_scans=500,
    repeats=2,
    interscan_ms=5.8,
    export_px=500,
    export_smooth_px=0.3,
    looks=16.0,
    speckle_beam=1.3,
    noise_density=1.0,  # one pair of repeats where the 3 mm pattern has three: every static voxel carries noise
    noise_line=0.005,  # the 6 mm export shows no banding (share of background variance in rows 0.003)
    line_gain_sd=0.02,
    local_background=(0.3, 60.0),
    display_hi=1.6,
)
PRESETS = {p.name: p for p in (ANGIOVUE_3MM, ANGIOVUE_6MM_HD, TRITON_3MM, TRITON_6MM, PLEX_3MM, PLEX_6MM)}


@dataclass
class Strengths:
    """Multipliers of the artifacts and offsets of a scan; all zeros give a clean field."""

    noise: float = 1.0
    speckle: float = 1.0
    line_noise: float = 1.0
    replica: float = 1.0
    motion: float = 1.0
    blink: float = 1.0
    signal_offset: float = 0.0  # of the whole scan, in units of S
    vignetting: float = 0.0  # loss of S at the corners
    tilt: float = 0.0  # difference of S from one edge to the other
    shadows: float = 0.0  # expected number of shadows of floaters
    defocus_um: float = 0.0  # added to the beam in quadrature
    doubling_um: float = 0.0  # residual misregistration of the two merged volumes

    @classmethod
    def clean(cls) -> "Strengths":
        return cls(noise=0.0, speckle=0.0, line_noise=0.0, replica=0.0, motion=0.0, blink=0.0)


# ----------------------------------------------------------------------------- layers


LAYER_ORDER = ("ILM", "NFL_GCL", "GCL_IPL", "IPL_INL", "INL_OPL", "OPL_ONL", "HFL_ONL", "ELM", "EZ", "RPE", "BM")
# Reflectance of the tissue between consecutive boundaries in dB below the nerve fibre layer:
# NFL, GCL, IPL, INL, OPL, Henle's fibres, ONL, ELM to EZ, EZ to RPE, RPE to BM. Assumed
# from the look of OCT B-scans (fibre and plexiform layers bright, nuclear layers dark, the
# outer nuclear layer darkest); no measured table was on hand. Above the ILM: vitreous.
LAYER_DB = (0.0, -6.0, -4.0, -8.0, -5.0, -11.0, -18.0, -10.0, -2.0, 0.0)
LAYER_REFLECTANCE = tuple(10.0 ** (db / 10.0) for db in LAYER_DB)
VITREOUS_REFLECTANCE = 0.001
# The tissue term of the overlap law scales with the reflectance of the tissue round the
# vessel; Preset.overlap_b holds for tissue of this reflectance (set so that vessels of the
# ganglion cell and inner plexiform layers widen as Mo 2016 measured).
REFERENCE_REFLECTANCE = 0.32


@dataclass
class LayerModel:
    """Depth (um below the ILM) of each boundary; `pit` thins the inner layers round a centre."""

    depths_um: dict = field(
        default_factory=lambda: {
            "ILM": 0.0,
            "NFL_GCL": 20.0,
            "GCL_IPL": 68.0,
            "IPL_INL": 111.0,
            "INL_OPL": 151.0,
            "OPL_ONL": 181.0,
            "HFL_ONL": 206.0,
            "ELM": 250.0,
            "EZ": 275.0,
            "RPE": 310.0,
            "BM": 330.0,
        }
    )
    pit_centre_mm: tuple[float, float] = (0.0, 0.0)
    pit_radii_mm: tuple[float, float] | None = None  # inner layers are thinnest inside the first, full outside the second
    pit_floor: float = 0.0  # share of the inner retina left at the centre of the pit
    pit_onl_extra_um: float = 60.0  # the outer nuclear layer is thicker by this at the centre of the pit
    pit_hfl_floor_um: float = 10.0  # Henle's fibres left under the centre of the pit
    uniform_reflectance: float | None = None  # a phantom: one reflectance for all tissue
    extra: dict = field(default_factory=lambda: {"STANDIN_100": 100.0, "STANDIN_130": 130.0})

    def inner_scale(self, x_mm: np.ndarray, y_mm: np.ndarray) -> np.ndarray:
        if self.pit_radii_mm is None:
            return np.ones(np.broadcast(x_mm, y_mm).shape)
        r = np.hypot(x_mm - self.pit_centre_mm[0], y_mm - self.pit_centre_mm[1])
        inner, outer = self.pit_radii_mm
        return self.pit_floor + (1.0 - self.pit_floor) * np.clip((r - inner) / max(outer - inner, 1e-9), 0.0, 1.0)

    def boundary(self, name: str, x_mm: np.ndarray, y_mm: np.ndarray) -> np.ndarray:
        """Depth of a boundary in um. The inner retina (down to OPL_ONL) scales with the pit;
        Henle's fibres thin with it down to a floor; the outer nuclear layer is thicker at the
        centre; the layers below keep their thickness."""
        scale = self.inner_scale(x_mm, y_mm)
        opl = self.depths_um["OPL_ONL"]
        fibres_full = self.depths_um["HFL_ONL"] - opl
        pit = self.pit_radii_mm is not None
        fibres = np.maximum(fibres_full * scale, self.pit_hfl_floor_um) if pit else fibres_full * scale
        if name == "ZEISS_OPL":
            return self.boundary("RPE", x_mm, y_mm) - 110.0
        if name == "ZEISS_IPL":
            return 0.7 * self.boundary("ZEISS_OPL", x_mm, y_mm)
        if name in self.extra:
            return self.extra[name] * scale
        depth = self.depths_um[name]
        if depth <= opl:
            return depth * scale
        if name == "HFL_ONL":
            return opl * scale + fibres
        bulge = self.pit_onl_extra_um * (1.0 - scale) if pit else 0.0
        return opl * scale + fibres + (depth - self.depths_um["HFL_ONL"]) + bulge


def slab_bounds(layers: LayerModel, rule: tuple, x_mm: np.ndarray, y_mm: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    (upper, upper_offset), (lower, lower_offset) = rule
    top = layers.boundary(upper, x_mm, y_mm) + upper_offset
    bottom = layers.boundary(lower, x_mm, y_mm) + lower_offset
    return top, np.maximum(bottom, top)


# ----------------------------------------------------------------------------- network


def prepare(nodes: pd.DataFrame, segments: pd.DataFrame, centre: tuple[float, float], side: float, margin_mm: float) -> dict:
    """Arrays in um of the segments that can touch the field; the tables are not changed."""
    xa = nodes["x"].reindex(segments["a"]).to_numpy(float) * 1000.0
    ya = nodes["y"].reindex(segments["a"]).to_numpy(float) * 1000.0
    za = nodes["depth"].reindex(segments["a"]).to_numpy(float) * 1000.0
    xb = nodes["x"].reindex(segments["b"]).to_numpy(float) * 1000.0
    yb = nodes["y"].reindex(segments["b"]).to_numpy(float) * 1000.0
    zb = nodes["depth"].reindex(segments["b"]).to_numpy(float) * 1000.0
    radius = segments["radius"].to_numpy(float) * 1000.0
    reach = 1000.0 * (side / 2 + margin_mm)
    cx, cy = 1000.0 * centre[0], 1000.0 * centre[1]
    keep = (
        (np.minimum(xa, xb) - radius < cx + reach)
        & (np.maximum(xa, xb) + radius > cx - reach)
        & (np.minimum(ya, yb) - radius < cy + reach)
        & (np.maximum(ya, yb) + radius > cy - reach)
    )
    speed = segments["speed"].to_numpy(float) if "speed" in segments else np.full(len(segments), np.nan)
    return {
        "xa": xa[keep],
        "ya": ya[keep],
        "za": za[keep],
        "xb": xb[keep],
        "yb": yb[keep],
        "zb": zb[keep],
        "radius": radius[keep],
        "kind": segments["kind"].to_numpy(int)[keep],
        "bed": segments["bed"].to_numpy(int)[keep],
        "speed": speed[keep],
        "row": np.nonzero(keep)[0],
    }


def flow_response(speed_mm_s: np.ndarray, preset: Preset) -> np.ndarray:
    """Share of the plateau that a vessel reaches: 1 - exp(-alpha t), alpha proportional to speed.

    A segment without a solved speed (NaN) is taken as saturated; speed 0 gives no signal."""
    alpha = preset.alpha_per_ms * np.where(np.isnan(speed_mm_s), np.inf, speed_mm_s) / preset.reference_speed_mm_s
    return 1.0 - np.exp(-alpha * preset.interscan_ms)


# ----------------------------------------------------------------------------- lumen canvases


@dataclass
class Canvas:
    """Fine lateral grid: pixel (row v, column u) has its centre at x = left + (u + 0.5) f,
    y = top - (v + 0.5) f (um)."""

    left: float
    top: float
    pitch: float
    size: int

    def u(self, x_um: np.ndarray) -> np.ndarray:
        return (x_um - self.left) / self.pitch - 0.5

    def v(self, y_um: np.ndarray) -> np.ndarray:
        return (self.top - y_um) / self.pitch - 0.5


def bin_count() -> int:
    return int(round((INNER_BOTTOM_UM - TOP_UM) / BIN_UM))


def rasterise_wide(net: dict, which: np.ndarray, weight: np.ndarray, canvas: Canvas) -> dict[int, np.ndarray]:
    """Lumen fill (0 to 255) of the wide segments per depth bin: the part of each fine pixel's
    column in the bin that lies inside the capsule of a segment, times the segment's weight."""
    bins = bin_count()
    out: dict[int, np.ndarray] = {}
    f, n = canvas.pitch, canvas.size
    for i in np.nonzero(which)[0]:
        r = net["radius"][i]
        ua, va, ub, vb = canvas.u(net["xa"][i]), canvas.v(net["ya"][i]), canvas.u(net["xb"][i]), canvas.v(net["yb"][i])
        pad = r / f + 1.0
        u0, u1 = int(np.floor(min(ua, ub) - pad)), int(np.ceil(max(ua, ub) + pad)) + 1
        v0, v1 = int(np.floor(min(va, vb) - pad)), int(np.ceil(max(va, vb) + pad)) + 1
        u0, v0, u1, v1 = max(u0, 0), max(v0, 0), min(u1, n), min(v1, n)
        if u1 <= u0 or v1 <= v0:
            continue
        px = canvas.left + (np.arange(u0, u1) + 0.5) * f
        py = canvas.top - (np.arange(v0, v1) + 0.5) * f
        dx, dy = px[None, :] - net["xa"][i], py[:, None] - net["ya"][i]
        ax, ay, az = net["xb"][i] - net["xa"][i], net["yb"][i] - net["ya"][i], net["zb"][i] - net["za"][i]
        length = float(np.sqrt(ax * ax + ay * ay + az * az))
        lo = np.full((py.size, px.size), np.inf)
        hi = np.full((py.size, px.size), -np.inf)
        for xn, yn, zn in ((net["xa"][i], net["ya"][i], net["za"][i]), (net["xb"][i], net["yb"][i], net["zb"][i])):
            rho2 = (px[None, :] - xn) ** 2 + (py[:, None] - yn) ** 2
            inside = rho2 <= r * r
            half = np.sqrt(np.where(inside, r * r - rho2, 0.0))
            lo = np.where(inside, np.minimum(lo, zn - half), lo)
            hi = np.where(inside, np.maximum(hi, zn + half), hi)
        if length > 1e-6:
            ux, uy, uz = ax / length, ay / length, az / length
            along0 = dx * ux + dy * uy - net["za"][i] * uz  # (q - A).u at z = 0
            a2 = 1.0 - uz * uz
            if a2 > 1e-9:
                b1 = -net["za"][i] - along0 * uz
                c0 = dx * dx + dy * dy + net["za"][i] ** 2 - along0**2 - r * r
                disc = b1 * b1 - a2 * c0
                ok = disc >= 0
                root = np.sqrt(np.where(ok, disc, 0.0))
                z_lo, z_hi = (-b1 - root) / a2, (-b1 + root) / a2
                if abs(uz) > 1e-9:
                    e0, e1 = (0.0 - along0) / uz, (length - along0) / uz
                    z_lo, z_hi = np.maximum(z_lo, np.minimum(e0, e1)), np.minimum(z_hi, np.maximum(e0, e1))
                else:
                    ok &= (along0 >= 0) & (along0 <= length)
                ok &= z_hi > z_lo
            else:  # a vertical segment
                ok = dx * dx + dy * dy <= r * r
                z_lo = np.full(ok.shape, min(net["za"][i], net["zb"][i]))
                z_hi = np.full(ok.shape, max(net["za"][i], net["zb"][i]))
            lo = np.where(ok, np.minimum(lo, z_lo), lo)
            hi = np.where(ok, np.maximum(hi, z_hi), hi)
        if not np.isfinite(lo).any():
            continue
        k0 = max(int(np.floor((lo[np.isfinite(lo)].min() - TOP_UM) / BIN_UM)), 0)
        k1 = min(int(np.floor((hi[np.isfinite(hi)].max() - TOP_UM) / BIN_UM)), bins - 1)
        for k in range(k0, k1 + 1):
            zk = TOP_UM + k * BIN_UM
            fill = np.clip(np.minimum(hi, zk + BIN_UM) - np.maximum(lo, zk), 0.0, BIN_UM) / BIN_UM
            if not fill.any():
                continue
            if k not in out:
                out[k] = np.zeros((n, n), np.uint8)
            block = out[k][v0:v1, u0:u1]
            np.maximum(block, np.round(255.0 * weight[i] * fill).astype(np.uint8), out=block)
    return out


def thin_samples(net: dict, which: np.ndarray, weight: np.ndarray, canvas: Canvas) -> dict:
    """Points along the thin segments that carry their lumen volume: three parallel lines whose
    weights give the second moment of a round lumen. A thin lumen is far below the beam, so only
    its volume per length and its place matter."""
    index = np.nonzero(which)[0]
    ax, ay, az = (net[k + "b"][index] - net[k + "a"][index] for k in "xyz")
    length = np.sqrt(ax**2 + ay**2 + az**2)
    count = np.maximum(1, np.ceil(length / (0.5 * canvas.pitch))).astype(int)
    seg = np.repeat(np.arange(len(index)), count)
    first = np.cumsum(count) - count
    t = (np.arange(count.sum()) - first[seg] + 0.5) / count[seg]
    x = net["xa"][index][seg] + t * ax[seg]
    y = net["ya"][index][seg] + t * ay[seg]
    z = net["za"][index][seg] + t * az[seg]
    r = net["radius"][index][seg]
    volume = np.pi * r**2 * (length / count)[seg] * weight[index][seg]
    flat = np.hypot(ax, ay)
    nx = np.where(flat > 1e-9, -ay / np.maximum(flat, 1e-9), 1.0)[seg]
    ny = np.where(flat > 1e-9, ax / np.maximum(flat, 1e-9), 0.0)[seg]
    xs, ys, zs, ws = [], [], [], []
    for offset, share in ((-0.7, 0.255), (0.0, 0.49), (0.7, 0.255)):
        xs.append(x + offset * r * nx)
        ys.append(y + offset * r * ny)
        zs.append(z)
        ws.append(share * volume)
    x, y, z, w = (np.concatenate(a) for a in (xs, ys, zs, ws))
    level = (z - TOP_UM) / BIN_UM - 0.5
    return {"u": canvas.u(x), "v": canvas.v(y), "k0": np.floor(level).astype(int), "frac": level - np.floor(level), "w": w}


def thin_bin(samples: dict, k: int, canvas: Canvas) -> np.ndarray | None:
    """Lumen fill of the thin segments in bin k (trilinear deposit of the sample points)."""
    n = canvas.size
    total = None
    for pick, share in ((samples["k0"] == k, 1.0 - samples["frac"]), (samples["k0"] + 1 == k, samples["frac"])):
        if not pick.any():
            continue
        u, v, w = samples["u"][pick], samples["v"][pick], (samples["w"] * share)[pick]
        u0, v0 = np.floor(u).astype(int), np.floor(v).astype(int)
        fu, fv = u - u0, v - v0
        for du, dv, part in ((0, 0, (1 - fu) * (1 - fv)), (1, 0, fu * (1 - fv)), (0, 1, (1 - fu) * fv), (1, 1, fu * fv)):
            uu, vv = u0 + du, v0 + dv
            good = (uu >= 0) & (uu < n) & (vv >= 0) & (vv < n)
            layer = np.bincount(vv[good] * n + uu[good], weights=(w * part)[good], minlength=n * n)
            total = layer if total is None else total + layer
    if total is None:
        return None
    return (total / (canvas.pitch**2 * BIN_UM)).reshape(n, n).astype(np.float32)


# ----------------------------------------------------------------------------- scan plan


def scan_plan(preset: Preset, strengths: Strengths, seed: int) -> list[dict]:
    """For each volume: per B-scan the offset of the eye (um), the share of light that motion
    between the repeats decorrelates, and whether the lid was closed. Residual events only: what
    tracking and re-scanning leave."""
    plans = []
    for volume in range(preset.volumes):
        rng = np.random.default_rng([seed, 11, volume])
        lines = preset.b_scans if volume == 0 else preset.a_scans
        offset = np.zeros((lines, 2))
        motion = np.zeros(lines)
        blink = np.zeros(lines, bool)
        events = []
        for _ in range(rng.poisson(preset.lines_per_volume * strengths.motion)):
            at = int(rng.integers(2, lines - 2))
            width = int(rng.choice([1, 1, 1, 1, 1, 2]))  # real line events are one line wide (90th percentile: 1 to 2)
            share = float(rng.uniform(*preset.line_strength))
            motion[at : at + width] = np.maximum(motion[at : at + width], share)
            step = rng.uniform(-1.0, 1.0, 2) * preset.displacement_um * strengths.motion
            hold = int(rng.integers(2, 12))  # lines until the tracker has brought the scan back
            offset[at : at + hold] += step
            events.append({"kind": "motion", "line": at, "width": width, "share": share, "offset_um": step.tolist(), "hold": hold})
        if rng.random() < preset.blink_rate * strengths.blink:
            at = int(rng.integers(0, lines - 8))
            width = int(rng.integers(3, 9))
            blink[at : at + width] = True
            events.append({"kind": "blink", "line": at, "width": width})
        plans.append({"offset_um": offset, "motion": motion, "blink": blink, "events": events, "fast_axis": "x" if volume == 0 else "y"})
    return plans


def signal_strength_map(preset: Preset, strengths: Strengths, seed: int, x_mm: np.ndarray, y_mm: np.ndarray, side: float) -> tuple[np.ndarray, list]:
    """Log reflectance over the field (same unit as S of Gao 2016: 800 per decade), relative to the reference."""
    rng = np.random.default_rng([seed, 12])
    half = side / 2
    s = np.full(x_mm.shape, strengths.signal_offset, float)
    s -= strengths.vignetting * ((x_mm**2 + y_mm**2) / (2 * half**2))
    angle = rng.uniform(0, 2 * np.pi)
    s += 0.5 * strengths.tilt * (np.cos(angle) * x_mm + np.sin(angle) * y_mm) / half
    shadows = []
    for _ in range(rng.poisson(strengths.shadows)):
        cx, cy = rng.uniform(-half, half, 2)
        radius = float(rng.uniform(0.08, 0.35) * side / 3.0)
        depth = float(rng.uniform(200.0, 800.0))
        s -= depth * np.exp(-((x_mm - cx) ** 2 + (y_mm - cy) ** 2) / (2 * radius**2))
        shadows.append({"x_mm": float(cx), "y_mm": float(cy), "radius_mm": radius, "depth": depth})
    return s, shadows


# ----------------------------------------------------------------------------- the volume


def _correlated(rng: np.random.Generator, shape: tuple, lateral: float, axial: float) -> np.ndarray:
    """Standard normal field with Gaussian correlation (sigmas in samples) across (k, row, column)."""
    noise = rng.standard_normal(shape, dtype=np.float32)
    if lateral <= 0 and axial <= 0:
        return noise
    smooth = ndimage.gaussian_filter(noise, (axial, lateral, lateral), mode="wrap")
    return smooth / smooth.std()


def acquire(
    net: dict,
    layers: LayerModel,
    preset: Preset,
    centre: tuple[float, float],
    seed: int,
    strengths: Strengths,
    outer: bool = False,
    phantom: list[dict] | None = None,
) -> dict:
    """The decorrelation volumes at the A-scan positions, in picture orientation (row 0 = +y).

    phantom: straight channels of rectangular section (for the bench tests of Su 2016), each
    {"x_um": centre, "width_um", "top_um", "bottom_um"}, running along y through the field.

    Returns per volume the voxel values with and without the light of shallower vessels, the
    noise-free signal of the vessels in place, and everything the labels need."""
    side = preset.field_mm
    pitch = 1000.0 * side / preset.a_scans
    fine = 2.0 if pitch < 11.0 else 3.0
    margin = 90.0
    size = int(np.ceil((1000.0 * side + 2 * margin) / fine))
    canvas = Canvas(left=1000.0 * centre[0] - 500.0 * side - margin, top=1000.0 * centre[1] + 500.0 * side + margin, pitch=fine, size=size)
    bins = bin_count()
    total_bins = bins if not outer else int(round((layers.depths_um["BM"] + 10.0 - TOP_UM) / BIN_UM))
    depth = TOP_UM + (np.arange(total_bins) + 0.5) * BIN_UM
    shape = (total_bins, preset.b_scans, preset.a_scans)

    gain = flow_response(net["speed"], preset)
    saturated = bool(np.all(gain >= 0.999))
    wide = net["radius"] >= (4.5 if fine <= 2.0 else 6.0)
    ones = np.ones(len(gain))
    wide_all = rasterise_wide(net, wide, ones, canvas)
    for channel in phantom or []:
        edges = canvas.left + np.arange(size + 1) * fine
        cover = np.clip(np.minimum(edges[1:], channel["x_um"] + channel["width_um"] / 2) - np.maximum(edges[:-1], channel["x_um"] - channel["width_um"] / 2), 0.0, fine) / fine
        for k in range(bins):
            zk = TOP_UM + k * BIN_UM
            share = np.clip(min(zk + BIN_UM, channel["bottom_um"]) - max(zk, channel["top_um"]), 0.0, BIN_UM) / BIN_UM
            if share > 0:
                layer = np.broadcast_to(np.round(255.0 * share * cover).astype(np.uint8)[None, :], (size, size))
                wide_all[k] = np.maximum(wide_all[k], layer) if k in wide_all else layer.copy()
    thin_all = thin_samples(net, ~wide, ones, canvas)
    wide_flow = wide_all if saturated else rasterise_wide(net, wide, gain, canvas)
    thin_flow = thin_all if saturated else thin_samples(net, ~wide, gain, canvas)

    plans = scan_plan(preset, strengths, seed)
    beam = np.hypot(preset.beam_fwhm_um, strengths.defocus_um) / 2.3548 / fine
    grid = 1000.0 * centre[0] - 500.0 * side + (np.arange(preset.a_scans) + 0.5) * pitch  # x of the columns
    rows_y = 1000.0 * centre[1] + 500.0 * side - (np.arange(preset.b_scans) + 0.5) * pitch  # y of the rows
    box = max(1, int(round(preset.scan_duty * pitch / fine)))

    def coordinates(plan: dict) -> tuple[np.ndarray, np.ndarray]:
        """Canvas coordinates of every A-scan of a volume, in picture orientation."""
        xx, yy = np.meshgrid(grid, rows_y)
        if plan["fast_axis"] == "x":
            xx = xx + plan["offset_um"][:, 0][:, None]
            yy = yy + plan["offset_um"][:, 1][:, None]
        else:
            xx = xx + plan["offset_um"][:, 0][None, :]
            yy = yy + plan["offset_um"][:, 1][None, :]
        return canvas.v(yy), canvas.u(xx)

    coords = [coordinates(plan) for plan in plans]
    lumen_all = [np.zeros(shape, np.float32) for _ in plans]
    lumen_flow = lumen_all if saturated else [np.zeros(shape, np.float32) for _ in plans]
    occupied = sorted(set(wide_all) | set(np.unique(thin_all["k0"])) | set(np.unique(thin_all["k0"] + 1)))
    for k in occupied:
        if k < 0 or k >= bins:
            continue
        for kind, wide_bins, thin, target in (("all", wide_all, thin_all, lumen_all), ("flow", wide_flow, thin_flow, lumen_flow)):
            if kind == "flow" and saturated:
                continue
            fill = thin_bin(thin, k, canvas)
            if k in wide_bins:
                large = wide_bins[k].astype(np.float32) / 255.0
                fill = large if fill is None else np.minimum(fill + large, 1.0)
            if fill is None:
                continue
            np.minimum(fill, 1.0, out=fill)
            blurred = ndimage.gaussian_filter(fill, beam, truncate=3.0)
            for v, plan in enumerate(plans):
                swept = ndimage.uniform_filter1d(blurred, box, axis=1 if plan["fast_axis"] == "x" else 0) if box > 1 else blurred
                target[v][k] = ndimage.map_coordinates(swept, coords[v], order=1, mode="constant")
    del wide_all, wide_flow

    xx_mm, yy_mm = np.meshgrid(grid / 1000.0, rows_y / 1000.0)
    layer_index = np.zeros(shape, np.int8)  # 0: above the ILM
    for name in LAYER_ORDER:
        layer_index += depth[:, None, None] >= layers.boundary(name, xx_mm, yy_mm)[None]
    reflectance = np.concatenate([[VITREOUS_REFLECTANCE], LAYER_REFLECTANCE, [LAYER_REFLECTANCE[-1]]])[layer_index].astype(np.float32)
    if layers.uniform_reflectance is not None:
        reflectance = np.where(layer_index > 0, np.float32(layers.uniform_reflectance), reflectance)
    del layer_index
    s_map, shadows = signal_strength_map(preset, strengths, seed, xx_mm - centre[0], yy_mm - centre[1], side)

    axial = preset.axial_fwhm_um / 2.3548 / BIN_UM
    volumes = []
    for v, plan in enumerate(plans):
        o_all = ndimage.gaussian_filter1d(lumen_all[v], axial, axis=0, mode="constant")
        o_flow = o_all if saturated else ndimage.gaussian_filter1d(lumen_flow[v], axial, axis=0, mode="constant")
        path_flow = (np.cumsum(o_flow, axis=0) - 0.5 * o_flow) * BIN_UM
        path_all = path_flow if saturated else (np.cumsum(o_all, axis=0) - 0.5 * o_all) * BIN_UM
        tail = 1.0 - np.exp(-path_flow / preset.tail_length_um)
        around = ndimage.gaussian_filter1d(reflectance, axial, axis=0, mode="nearest")
        tissue = preset.overlap_b * around / REFERENCE_REFLECTANCE * (1.0 - o_all)
        del around
        in_place = o_flow / (o_all + tissue)
        weight = np.minimum(reflectance / REFERENCE_REFLECTANCE, 1.0)  # as bright as the vessel on the plexiform layers
        replica = strengths.replica * tissue * weight * tail / (o_all + tissue)
        del tail, tissue, weight

        local = (s_map[None, :, :] - preset.blood_attenuation * path_all).astype(np.float32)  # S of the voxel's light, layer apart
        layer_s = (800.0 * np.log10(reflectance)).astype(np.float32)
        seen = ndtr((S_REFERENCE + local + layer_s - preset.mask_level) / preset.mask_width).astype(np.float32)
        seen_flow = ndtr((S_REFERENCE + local - preset.flow_mask_level) / preset.mask_width)
        seen_flow = seen_flow * ndtr((preset.penetration_um - path_all) / (0.25 * preset.penetration_um))
        flow_gain = (seen_flow * 10.0 ** (preset.signal_coupling * local / 1600.0)).astype(np.float32)
        del seen_flow, path_all, path_flow

        z_corr = axial
        rng = np.random.default_rng([seed, 21, v])
        if strengths.speckle > 0:
            # speckle of flow is shared by neighbouring A-scans as far as their beams overlap
            shared = preset.speckle_beam * beam * fine / pitch
            sigma = np.sqrt(np.log1p(strengths.speckle**2 / preset.looks))
            speckle = np.exp(sigma * _correlated(rng, shape, shared, z_corr) - 0.5 * sigma**2)
        else:
            speckle = 1.0
        rng = np.random.default_rng([seed, 22, v])
        if strengths.noise > 0:
            # Noise voxels of static tissue: voxels just above the reflectance mask, whose
            # decorrelation is as large as that of flow. Their share rises linearly with the
            # signal strength (Gao 2016) and falls with the reflectance of the layer; tissue
            # that the mask hides at the reference strength, and vitreous, have none.
            rise = np.clip((S_REFERENCE + local - preset.noise_zero_s) / (S_REFERENCE - preset.noise_zero_s), 0.0, None)
            share = preset.noise_density * (max(LAYER_REFLECTANCE) / reflectance) ** preset.noise_exponent
            share = np.minimum(share, 1.0) * ndtr((S_REFERENCE + layer_s - preset.mask_level) / preset.mask_width) * rise
            dots = rng.random(shape, dtype=np.float32) < share
            static = (strengths.noise * preset.noise_static) * rng.standard_exponential(shape, dtype=np.float32) * dots
            del rise, share, dots
        else:
            static = np.zeros(shape, np.float32)
        del local, layer_s
        rng = np.random.default_rng([seed, 23, v])
        lines = preset.b_scans if plan["fast_axis"] == "x" else preset.a_scans
        common = strengths.line_noise * preset.noise_line * rng.standard_normal(lines)
        banding = np.exp(strengths.line_noise * preset.line_gain_sd * rng.standard_normal(lines))
        moved = plan["motion"]
        along = (slice(None), None) if plan["fast_axis"] == "x" else (None, slice(None))
        common_map, moved_map, blink_map, band_map = common[along], moved[along], plan["blink"][along], banding[along]

        def assemble(copy_share: float) -> np.ndarray:
            """Voxel values with this share of the replica: flow where the lumen returns light,
            the replica and the light that motion decorrelates where the tissue is seen."""
            lit = in_place * flow_gain + (copy_share * replica + (1.0 - in_place) * moved_map[None]) * seen
            value = np.maximum(np.maximum(lit * speckle * band_map[None], static) + common_map[None] * seen, 0.0)
            return np.where(blink_map[None], 0.0, value).astype(np.float32)

        volumes.append(
            {
                "with_replica": assemble(1.0),
                "residual": assemble(preset.removal_residual),
                "in_place": assemble(0.0),
                "signal": (in_place * flow_gain).astype(np.float32),  # noise-free, vessels in place only
                "replica": replica.astype(np.float32),
                "static": np.where(blink_map[None], 0.0, static).astype(np.float32),
                "reflectance": reflectance,
                "plan": plan,
            }
        )
        del speckle, static, seen, flow_gain
    return {
        "volumes": volumes,
        "depth_um": depth,
        "x_mm": xx_mm,
        "y_mm": yy_mm,
        "pitch_um": pitch,
        "signal_strength": s_map,
        "shadows": shadows,
        "lumen": lumen_all,
        "lumen_flow": lumen_flow,
        "doubling_px": _doubling(strengths, seed, pitch),
        "canvas": canvas,
    }


def _doubling(strengths: Strengths, seed: int, pitch_um: float) -> np.ndarray:
    """Offset (rows, columns, in pixels) by which the second volume is misregistered."""
    angle = np.random.default_rng([seed, 13]).uniform(0, 2 * np.pi)
    return strengths.doubling_um / pitch_um * np.array([np.sin(angle), np.cos(angle)])


# ----------------------------------------------------------------------------- projection


def slab_mask(layers: LayerModel, rule: tuple, acquired: dict) -> np.ndarray:
    top, bottom = slab_bounds(layers, rule, acquired["x_mm"], acquired["y_mm"])
    depth = acquired["depth_um"][:, None, None]
    return (depth >= top[None]) & (depth < bottom[None])


def project(volume: np.ndarray, mask: np.ndarray, how: str) -> np.ndarray:
    if how == "max":
        return np.where(mask, volume, 0.0).max(axis=0)
    count = np.maximum(mask.sum(axis=0), 1)
    return np.where(mask, volume, 0.0).sum(axis=0) / count


def en_face(acquired: dict, layers: LayerModel, preset: Preset, slab: str, removal: str | None = None, rules: dict | None = None) -> dict:
    """One slab of every volume, merged.

    removal: None (the preset's) or "none"; "residual": the device's removal by its result, a
    share of the replica left; "resolved": the projection-resolved rule run on the volume;
    "subtract": the shallower slab times the replica share taken off the picture."""
    rules = preset.slabs if rules is None else rules
    removal = preset.removal if removal is None else removal
    mask = slab_mask(layers, rules[slab], acquired)
    shallow = slab_mask(layers, (("ILM", -60.0), rules[slab][0]), acquired)
    pictures, replicas, signals, copies = [], [], [], []
    weight = np.where(mask, np.minimum(acquired["volumes"][0]["reflectance"] / REFERENCE_REFLECTANCE, 1.0), 0.0).max(axis=0)
    for index, volume in enumerate(acquired["volumes"]):
        # Replica of the vessels of shallower slabs only: light that crossed their blood (path
        # above the top of this slab) on the most reflective tissue of the slab.
        above = np.where(shallow, acquired["lumen_flow"][index], 0.0).sum(axis=0) * BIN_UM
        copies.append(weight * (1.0 - np.exp(-above / preset.tail_length_um)))
        if removal == "residual" and shallow.any():
            picture = project(volume["residual"], mask, preset.projection)
        elif removal == "resolved" and shallow.any():
            picture = project(_resolved(volume, preset.removal_gain), mask, preset.projection)
        elif removal == "subtract" and shallow.any():
            raw = project(volume["with_replica"], mask, preset.projection)
            above = project(volume["with_replica"], shallow, preset.projection)
            picture = np.maximum(raw - preset.removal_gain * above * _replica_share(volume, mask, shallow, preset), 0.0)
        else:
            picture = project(volume["with_replica"], mask, preset.projection)
        pictures.append(picture)
        replicas.append(project(volume["replica"], mask, preset.projection))
        signals.append(project(volume["signal"], mask, preset.projection))
    shift = acquired["doubling_px"]
    if len(pictures) > 1 and np.any(shift != 0):
        pictures[1] = ndimage.shift(pictures[1], shift, order=1, mode="nearest")
    return {
        "picture": np.mean(pictures, axis=0),
        "replica_above": np.mean(copies, axis=0),
        "replica": np.mean(replicas, axis=0),
        "signal": np.mean(signals, axis=0),
        "per_volume": pictures,
        "mask": mask,
    }


def _resolved(volume: dict, gain: float) -> np.ndarray:
    if "resolved" not in volume:
        value = volume["with_replica"]
        normalised = value / np.sqrt(volume["reflectance"] / max(LAYER_REFLECTANCE))
        above = np.maximum.accumulate(normalised, axis=0)
        above = np.concatenate([np.zeros_like(above[:1]), above[:-1]])
        volume["resolved"] = np.where(normalised > gain * above, value, volume["static"]).astype(np.float32)
    return volume["resolved"]


def _replica_share(volume: dict, mask: np.ndarray, shallow: np.ndarray, preset: Preset) -> float:
    """Scale of the shallow picture that slab subtraction takes away: the replica of a saturated
    vessel in this slab relative to the vessel itself (what a device calibrates once)."""
    replica = project(volume["replica"], mask, preset.projection)
    above = project(volume["signal"], shallow, preset.projection)
    strong = above > 0.8
    return float(np.median(replica[strong] / above[strong])) if strong.sum() > 20 else 0.0


# ----------------------------------------------------------------------------- export


def export(picture: np.ndarray, preset: Preset) -> np.ndarray:
    """The 8-bit picture a device writes: grid, smoothing, local background, display curve."""
    out = picture.astype(float)
    if preset.export_px != out.shape[0]:
        out = ndimage.zoom(out, preset.export_px / out.shape[0], order=1, grid_mode=True, mode="nearest")
    if preset.export_smooth_px > 0:
        out = ndimage.gaussian_filter(out, preset.export_smooth_px)
    weight, sigma_um = preset.local_background
    if weight > 0:
        um = 1000.0 * preset.field_mm / preset.export_px
        out = out - weight * ndimage.gaussian_filter(out, sigma_um / um)
    scaled = np.clip((out - preset.display_lo) / (preset.display_hi - preset.display_lo), 0.0, 1.0)
    return np.round(255.0 * scaled**preset.display_gamma).astype(np.uint8)


def randomise(preset: Preset, rng: np.random.Generator) -> tuple[Preset, Strengths]:
    """One scan as it might come from this device, for training data: the constants of the
    preset perturbed within the spread of real scans, and artifacts drawn down to none.
    Ranges and their evidence: design.md, section 4."""
    if rng.random() < 0.1:
        return preset, Strengths.clean()
    six = preset.field_mm > 4.0
    strengths = Strengths(
        noise=float(rng.uniform(0.5, 1.6)),
        speckle=float(rng.uniform(0.6, 1.4)),
        line_noise=float(rng.uniform(0.0, 3.0)),
        replica=float(rng.uniform(0.0, 1.5)),
        motion=float(0.0 if rng.random() < 0.3 else rng.lognormal(0.0, 0.8)),
        blink=float(rng.uniform(0.0, 2.0)),
        signal_offset=float(np.clip(rng.normal(0.0, preset.signal_sd), -350.0, 250.0)),
        vignetting=float(rng.uniform(0.0, 250.0 if six else 80.0)),
        tilt=float(rng.normal(0.0, 120.0 if six else 40.0)),
        shadows=float(0.25 if rng.random() < 0.15 else 0.0) * 4.0,
        defocus_um=float(0.0 if rng.random() < 0.8 else rng.uniform(0.0, 15.0)),
        doubling_um=float(0.0 if preset.volumes < 2 or rng.random() < 0.9 else rng.uniform(10.0, 40.0)),
    )
    varied = replace(
        preset,
        beam_fwhm_um=preset.beam_fwhm_um * float(rng.uniform(0.9, 1.4)),
        export_smooth_px=float(np.clip(preset.export_smooth_px + rng.normal(0.0, 0.12), 0.0, 1.0)),
        display_hi=preset.display_hi * float(rng.uniform(0.8, 1.25)),
        display_gamma=float(rng.uniform(0.8, 1.2)),
        display_lo=preset.display_lo + float(rng.uniform(0.0, 0.03)),
        removal=str(rng.choice([preset.removal, preset.removal, "none"])),
        removal_residual=float(rng.uniform(0.0, 0.8)),
    )
    return varied, strengths


# ----------------------------------------------------------------------------- top level


def render(
    nodes: pd.DataFrame,
    segments: pd.DataFrame,
    layers: LayerModel,
    preset: Preset,
    centre: tuple[float, float] = (0.0, 0.0),
    seed: int = 0,
    strengths: Strengths | None = None,
    slabs: tuple[str, ...] = ("superficial", "deep_complex", "all"),
    rules: dict | None = None,
    outer: bool = False,
    phantom: list[dict] | None = None,
) -> dict:
    """Pictures of the slabs (the deeper ones with the device's removal and without) and what
    the labels need. See labels.py for the labels."""
    strengths = Strengths() if strengths is None else strengths
    start = time.time()
    net = prepare(nodes, segments, centre, preset.field_mm, 0.1)
    acquired = acquire(net, layers, preset, centre, seed, strengths, outer=outer, phantom=phantom)
    out = {"preset": preset.name, "seed": seed, "slabs": {}, "net": net, "acquired": acquired}
    for slab in slabs:
        result = en_face(acquired, layers, preset, slab, rules=rules)
        entry = {
            "picture": export(result["picture"], preset),
            "decorrelation": result["picture"],
            "signal": result["signal"],
            "replica": result["replica"],
            "replica_above": strengths.replica * result["replica_above"],
            "mask": result["mask"],
        }
        if slab not in ("superficial", "all", "retina"):
            raw = en_face(acquired, layers, preset, slab, removal="none", rules=rules)
            entry["picture_no_removal"] = export(raw["picture"], preset)
            entry["decorrelation_no_removal"] = raw["picture"]
        out["slabs"][slab] = entry
    out["seconds"] = time.time() - start
    out["events"] = [plan["events"] for plan in (v["plan"] for v in acquired["volumes"])]
    return out
