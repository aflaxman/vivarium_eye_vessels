"""Prototype of the OCTA instrument model, label "export": fitted to the pictures that devices deliver.

    import instrument as oi
    scene = oi.Scene(nodes, segments, meta, oi.PRESETS["angiovue_3mm"])       # geometry, once per eye and preset
    shot = oi.render(scene, seed=0)                                           # one acquisition
    shot.images["superficial"], shot.images["deep"], shot.images["deep_raw"], shot.images["all"]   # uint8
    shot.linear[...]            # the same before the display curve (1.0 = plateau of a wide vessel)
    labels = oi.labels(scene, shot)                                           # dict of label arrays

The chain works in the plane of the picture, one layer per bed and slab (docs: design.md, section 1):

 1 lumen      exact coverage of the fine grid (pitch / 4) by the lumens of each layer        raster.coverage
 2 beam       Gaussian of the beam; o = share of the beam on the lumen
 3 overlap    s = o / (B (1 - o) + o), times the flow response of the segment (default 1)
 4 scan       integration along the fast axis over one A-scan; sampling at the pitch; displacement
 5 speckle    gamma noise of the flow signal, correlated along the fast axis
 6 slab       maximum over the layers of the slab; tails of all shallower layers; shadows
 7 lines      motion lines, band gain, blink; merging of volumes
 8 smoothing  lateral smoothing of the volume (registration and merging)
 9 background maximum over the depth cells of a slab of the static noise; pit and tissue
10 removal    projection removal (none, resolved, subtract); B-scan offset removal; local background subtraction
11 export     grid, display curve, grey levels, file format

Every array of a rendering is on the acquisition grid (row 0 superior, column 0 at the smallest x)
unless its name says fine. The same scene, seed and strengths give the same pictures.
"""
from __future__ import annotations

import io
import json
from dataclasses import dataclass, field, replace
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from scipy import special

import raster

# ----------------------------------------------------------------------------- parameters


@dataclass(frozen=True)
class Background:
    """Static noise of one slab after the maximum over its depth cells (units: plateau of a wide vessel).

    One cell: offset + scale * X, X with a median of 0 and an exponential ("laplace") or normal upper
    tail; the picture shows max(0, largest of K such values). K follows the thickness of the slab:
    `cells` at the centre of the foveal pit, `cells_tissue` where the slab has its full thickness.
    `tissue` multiplies offset and scale at full thickness (1: the same level as in the pit)."""

    scale: float
    offset: float = 0.0
    cells: float = 1.0
    cells_tissue: float = 6.0
    family: str = "laplace"
    corr_fast: float = 0.6  # sigma (acquisition pixels) of the Gaussian that correlates the noise along the fast axis
    corr_slow: float = 0.6
    tissue: float = 1.0
    tissue_power: float = 1.0  # the level changes with thickness^power (1: in proportion)

    def quantile(self, share: float, thickness: float = 0.78, gain: float = 1.0) -> float:
        """Value below which `share` of the pixels stay where the slab has `thickness` (0 pit, 1 full)."""
        k = self.cells + (self.cells_tissue - self.cells) * thickness
        u = share ** (1.0 / max(k, 1e-3))
        x = (-np.log(2.0 * (1.0 - u)) if u >= 0.5 else np.log(2.0 * u)) if self.family == "laplace" else float(special.ndtri(u))
        return float(max(0.0, (self.offset + self.scale * x) * (1.0 + (self.tissue - 1.0) * thickness**self.tissue_power) * gain))


@dataclass(frozen=True)
class Display:
    """Linear value to grey level: 255 * clip((v - black) / (white - black))^gamma, then `levels` grey levels."""

    black: float = 0.0
    white: float = 1.25
    gamma: float = 1.0
    levels: int = 256
    jpeg_quality: int | None = None


@dataclass(frozen=True)
class Motion:
    """Eye motion left in the picture after tracking, per acquired volume."""

    # Bulk motion between the repeats of a B-scan decorrelates everything in it: a value v becomes
    # v + d (1 - v), with d the decorrelation that the motion adds (v = 1: free flow, which cannot rise).
    raise_share: float = 0.0  # share of the B-scans with a small added decorrelation
    raise_mean: float = 0.0  # its mean (exponential distribution)
    line_rate: float = 0.0  # B-scans with a large added decorrelation (lines), Poisson mean
    line_strong_share: float = 0.4  # share of them that are plain white lines
    line_faint: tuple[float, float] = (0.08, 0.25)  # d of a faint line (uniform range)
    line_strong: tuple[float, float] = (0.3, 0.9)  # d of a white line
    break_rate: float = 0.0  # displacement steps between B-scans, Poisson mean
    break_um: float = 8.0  # SD of the step of a break along each axis
    band_probability: float = 0.0  # a band of B-scans with another gain (refocus, tear film)
    band_gain: tuple[float, float] = (0.6, 0.9)
    blink_probability: float = 0.0  # a band of B-scans without signal
    blink_width: tuple[int, int] = (3, 12)


@dataclass(frozen=True)
class Preset:
    name: str
    device: str
    field_mm: float
    pixels: int  # A-scans per B-scan and B-scans per volume
    export_pixels: int
    beam_fwhm_um: float
    overlap_b: float
    repeats: int
    interscan_ms: float
    axial_fwhm_um: float = 0.0  # axial resolution of the angiogram; 0: a lumen always fills its depth cell
    axial_profile: str = "flat"  # flat: a vessel fills the depth cell as its diameter does; round: chord by chord across the lumen
    volumes: int = 1  # 2: one x-fast and one y-fast volume, registered and averaged
    scan_duty: float = 1.0  # share of the pitch over which one A-scan integrates along the fast axis
    speckle_cv: float = 0.2  # of the flow signal of one pixel of the final (merged) volume
    speckle_corr: float = 0.2  # correlation of that speckle between neighbouring A-scans of a B-scan
    smooth_px: float = 0.6  # lateral smoothing of the volume, sigma in acquisition pixels
    row_gain_sd: float = 0.0  # B-scan to B-scan gain (bulk motion residue)
    row_offset_removal: float = 0.0  # strength of the B-scan offset removal (0: none, 1: line means equalised)
    unsharp_amount: float = 0.0  # local background subtraction of the export: I - amount * (Gaussian * I), not below 0
    unsharp_px: float = 4.0  # sigma of that Gaussian (pixels)
    tail_weight: float = 0.6  # tail of a shallower vessel in a deeper slab, relative to its own signal
    tail_speckle_cv: float = 0.3
    removal: str = "resolved"  # none | resolved | subtract
    removal_residue: float = 0.1  # share of the tail that survives the removal
    removal_alpha: float = 1.0  # in situ flow is kept where it exceeds alpha * tail
    shadow: float = 0.3  # attenuation under vessels (exp(-shadow * thickness / 50 um))
    background: dict = field(default_factory=dict)  # slab -> Background
    display: dict = field(default_factory=dict)  # slab -> Display
    motion: Motion = Motion()
    flow_amplitude_coupling: float = 0.0  # 0: flow signal is a ratio (decorrelation); 1: follows reflectance (OMAG)
    alpha0_per_ms: float | None = None  # None: saturated flow response; else decay rate at speed0
    speed0_mm_s: float = 1.3
    slab_rule: str = ""

    @property
    def pitch_mm(self) -> float:
        return self.field_mm / self.pixels


SLABS = ("superficial", "deep", "all")  # "deep" is the deep complex; "deep_raw" is the same before removal


def _display(**slabs: Display) -> dict:
    return dict(slabs)


PRESETS: dict[str, Preset] = {}


def _register(preset: Preset) -> None:
    PRESETS[preset.name] = preset


# Values are fitted on exported pictures with fit_*.py (design.md, table of parameters); the numbers
# here are the result of those fits and are overwritten below from presets_fitted.json when it exists.
_register(
    Preset(
        name="angiovue_3mm", device="angiovue", field_mm=3.0, pixels=304, export_pixels=304,
        beam_fwhm_um=8.6, overlap_b=0.32, repeats=2, interscan_ms=5.0, volumes=2, axial_fwhm_um=18.0,
        speckle_cv=0.15, speckle_corr=0.15, smooth_px=0.5, tail_weight=0.6, removal="resolved",
        background={
            "superficial": Background(scale=0.042, cells=1.0, cells_tissue=6.6),
            "deep": Background(scale=0.07, cells=5.0, cells_tissue=6.0),
            "all": Background(scale=0.07, cells=5.0, cells_tissue=6.0),
        },
        display=_display(superficial=Display(white=1.25, levels=84), deep=Display(white=1.1, levels=84), all=Display(white=1.15, levels=84)),
        motion=Motion(line_rate=0.05, break_rate=0.8, break_um=6.0),
        slab_rule="superficial: ILM to 9 um above IPL/INL; deep complex: from there to 9 um below OPL/ONL (Lavia 2019)",
    )  # fmt: skip
)
_register(
    Preset(
        name="triton_3mm", device="triton", field_mm=3.0, pixels=320, export_pixels=320,
        beam_fwhm_um=11.8, overlap_b=0.32, repeats=4, interscan_ms=3.6, volumes=1, axial_fwhm_um=8.0,
        speckle_cv=0.25, speckle_corr=0.4, smooth_px=0.5, row_gain_sd=0.04, tail_weight=0.6, removal="resolved",
        background={
            "superficial": Background(scale=0.06, cells=1.4, cells_tissue=5.0),
            "deep": Background(scale=0.06, cells=6.0, cells_tissue=6.0),
            "all": Background(scale=0.06, cells=6.0, cells_tissue=6.0),
        },
        display=_display(superficial=Display(white=1.05, jpeg_quality=75), deep=Display(white=1.05, jpeg_quality=75), all=Display(white=1.05, jpeg_quality=75)),
        motion=Motion(line_rate=0.5, break_rate=1.5, break_um=12.0, band_probability=0.05),
        slab_rule="superficial: 2.6 um below ILM to 15.6 um below IPL/INL; deep: 15.6 to 70.2 um below IPL/INL (Li 2018, Table 1)",
    )  # fmt: skip
)
_register(
    Preset(
        name="plex_3mm", device="plex", field_mm=3.0, pixels=300, export_pixels=300,
        beam_fwhm_um=11.8, overlap_b=0.32, repeats=4, interscan_ms=3.5, volumes=1, axial_fwhm_um=6.3,
        speckle_cv=0.2, speckle_corr=0.6, smooth_px=0.5, row_offset_removal=0.65, tail_weight=0.6, removal="subtract",
        flow_amplitude_coupling=1.0,
        background={
            "superficial": Background(scale=0.06, offset=0.09, cells=1.0, cells_tissue=1.0, family="normal", corr_fast=0.85, corr_slow=0.6, tissue=0.2),
            "deep": Background(scale=0.05, offset=0.06, cells=1.0, cells_tissue=1.0, family="normal", corr_fast=0.7, corr_slow=0.5, tissue=0.2),
            "all": Background(scale=0.07, offset=0.11, cells=1.0, cells_tissue=1.0, family="normal", corr_fast=0.85, corr_slow=0.6, tissue=0.2),
        },
        display=_display(superficial=Display(white=1.2), deep=Display(white=1.2), all=Display(white=1.2)),
        motion=Motion(line_rate=0.0, break_rate=1.5, break_um=5.0),
        slab_rule="superficial: ILM to IPL, with IPL := ILM + 70 % of (ILM to OPL); deep: IPL to OPL, OPL := RPE - 110 um (Zeiss; AROMA record)",
    )  # fmt: skip
)


# Profile of the stand-in for "how much of the inner retina the slab holds" (0 centre of the pit, 1 full),
# against the radius in units of the radius of the avascular zone. Fitted on the share of zero pixels
# against the distance from the edge of the zone in AngioVue exports (UT-FSOCTA and ROSE-1, superficial):
# 0.50 at the centre, 0.28 at 95 um inside the edge, 0.10 at 50 um, 0.03 at the edge, 0.01 far outside.
PIT_FLAT = 0.35  # the slab is thinnest inside this share of the zone radius
PIT_EDGE = 0.78  # value at the edge of the zone
PIT_RIM = 1.5  # full from this radius on


def preset_from_dict(d: dict) -> Preset:
    d = dict(d)
    d["background"] = {slab: Background(**b) for slab, b in d["background"].items()}
    d["display"] = {slab: Display(**b) for slab, b in d["display"].items()}
    d["motion"] = Motion(**{k: tuple(v) if isinstance(v, list) else v for k, v in d["motion"].items()})
    return Preset(**d)


FITTED = Path(__file__).with_name("presets_fitted.json")
if FITTED.exists():
    for _name, _values in json.loads(FITTED.read_text()).items():
        PRESETS[_name] = preset_from_dict(_values)
# six-millimetre patterns start from the three-millimetre fit of the device until they have a fit of their own
for _name, _base, _pixels, _repeats in (("angiovue_6mm", "angiovue_3mm", 400, 2), ("triton_6mm", "triton_3mm", 320, 4), ("plex_6mm", "plex_3mm", 500, 2)):
    if _name not in PRESETS:
        PRESETS[_name] = replace(PRESETS[_base], name=_name, field_mm=6.0, pixels=_pixels, export_pixels=_pixels, repeats=_repeats)


def overlap_law(o: np.ndarray, b: float) -> np.ndarray:
    """Saturating response to the share o of the beam that lies on moving blood (Su 2016, Eq. 5)."""
    return o / (b * (1.0 - o) + o + 1e-12)


def flow_response(speed: np.ndarray, preset: Preset) -> np.ndarray:
    """1 - exp(-alpha tau) with alpha proportional to speed (Hwang 2023); 1 where speed is unknown."""
    if preset.alpha0_per_ms is None:
        return np.ones_like(speed, dtype=float)
    alpha = preset.alpha0_per_ms * np.where(np.isfinite(speed), speed, np.inf) / preset.speed0_mm_s
    return np.where(np.isfinite(speed), 1.0 - np.exp(-alpha * preset.interscan_ms), 1.0)


def axial_fill(chord_mm: np.ndarray, preset: Preset) -> np.ndarray:
    """Share of the depth cell of the angiogram that blood fills along a chord of that length:
    erf(chord / (2 sqrt 2 sigma_z)); 1 where the angiogram is taken to resolve every lumen."""
    if preset.axial_fwhm_um <= 0:
        return np.ones_like(chord_mm, dtype=float)
    sigma = preset.axial_fwhm_um / 2.3548 / 1000.0
    return special.erf(np.asarray(chord_mm, dtype=float) / (2.0 * np.sqrt(2.0) * sigma))


def mean_axial_fill(radius_mm: np.ndarray, preset: Preset) -> np.ndarray:
    """Mean of axial_fill over the width of a round lumen (chord 2 sqrt(r^2 - x^2))."""
    x = (np.arange(40) + 0.5) / 40.0
    chord = 2.0 * np.asarray(radius_mm, dtype=float)[:, None] * np.sqrt(1.0 - x[None, :] ** 2)
    return axial_fill(chord, preset).mean(axis=1)


# ----------------------------------------------------------------------------- layer model


@dataclass(frozen=True)
class StandinLayers:
    """Layer model of the stand-in networks: flat boundaries (mm below the inner limiting membrane)."""

    superficial_bottom: float = 0.091
    intermediate_bottom: float = 0.136
    deep_bottom: float = 0.200

    def boundaries(self) -> tuple[float, ...]:
        return (self.superficial_bottom, self.deep_bottom)

    def slab_of(self, depth: np.ndarray) -> np.ndarray:
        """0 superficial, 1 deep complex, 2 below every slab."""
        return np.digitize(depth, self.boundaries())

    def thickness_um(self, slab: str) -> float:
        return {"superficial": 1000 * self.superficial_bottom, "deep": 1000 * (self.deep_bottom - self.superficial_bottom), "all": 1000 * self.deep_bottom}[slab]


# ----------------------------------------------------------------------------- scene


def _kernel_box(width: float) -> np.ndarray:
    """Symmetric box of `width` fine pixels (may be fractional), normalised."""
    half = width / 2.0
    reach = int(np.ceil(half + 0.5))
    x = np.arange(-reach, reach + 1)
    weight = np.clip(half + 0.5 - np.abs(x), 0.0, 1.0)
    return weight / weight.sum()


class Scene:
    """What does not change between acquisitions of one eye with one preset: the layers on the fine grid."""

    def __init__(self, nodes, segments, meta: dict, preset: Preset, layers: StandinLayers | None = None, margin: int = 8, centre=None):
        self.preset, self.meta = preset, meta
        self.layer_model = layers or StandinLayers()
        centre = tuple(meta["field"]["centre"]) if centre is None else tuple(centre)
        self.grid = raster.Grid(centre, preset.field_mm, preset.pitch_mm, 4, margin)
        speed = segments["speed"].to_numpy() if "speed" in segments else np.full(len(segments), np.nan)
        seg = raster.segments_of(nodes, segments, self.grid, flow_response(speed, preset))
        seg = raster.split_at_depths(seg, self.layer_model.boundaries())
        self.segments = seg
        slab = self.layer_model.slab_of(seg.depth)
        large = seg.kind != raster.CAPILLARY
        self.layers: list[dict] = []
        for slab_index in (0, 1):
            for group, chosen in (("large", large), ("capillary", ~large)):
                for bed in sorted(set(seg.bed[chosen & (slab == slab_index)].tolist())):
                    keep = chosen & (slab == slab_index) & (seg.bed == bed)
                    part = seg.take(keep)
                    # weight of a lumen in the beam: flow response times the share of the depth cell it fills.
                    # flat: the share that its diameter fills, over the whole lumen. round: large vessels by
                    # bands across the round lumen, capillaries by the mean over their width.
                    if group == "large" and preset.axial_fwhm_um > 0 and preset.axial_profile == "round":
                        chord = 2.0 * part.radius[:, None] * np.sqrt(1.0 - np.array(raster.BAND_MIDDLES)[None, :] ** 2)
                        weighted = raster.banded_coverage(self.grid, part, part.weight[:, None] * axial_fill(chord, preset))
                    else:
                        fill = part.weight * (mean_axial_fill(part.radius, preset) if preset.axial_profile == "round" else axial_fill(2.0 * part.radius, preset))
                        filled = raster.Segments(**{**{n: getattr(part, n) for n in raster.Segments.__dataclass_fields__}, "weight": fill})
                        weighted = raster.coverage(self.grid, filled, weighted=True) if (fill < 0.999).any() else None
                    self.layers.append(
                        {
                            "slab": slab_index,
                            "group": group,
                            "bed": int(bed),
                            "segments": part,
                            "depth": float(np.average(part.depth, weights=np.maximum(part.radius, 1e-9))),
                            "coverage": raster.coverage(self.grid, part),
                            "weighted": weighted,
                        }
                    )
        self.layers.sort(key=lambda layer: layer["depth"])
        self._signal_cache: dict = {}
        # tissue of the inner retina: 0 in the foveal pit, 1 outside (stand-in: from the outline of the avascular zone)
        self.tissue_fine = self._tissue()
        # thickness of blood above every point, for shadows (in units of 50 um)
        weight = np.minimum(seg.radius / 0.025, 4.0) * (np.pi / 4)  # mean chord of a round lumen = pi r / 2; 50 um -> 1
        thick = raster.Segments(**{**{n: getattr(seg, n) for n in raster.Segments.__dataclass_fields__}, "weight": np.clip(weight / 4.0, 0, 1)})
        self.blood_fine = 4.0 * raster.coverage(self.grid, thick.take((slab == 0) & (seg.radius >= 0.0075)), weighted=True)

    def _tissue(self) -> np.ndarray:
        """How much of the inner retina the slab holds: 0 at the centre of the foveal pit, 1 outside it.
        A layer model gives this from its thicknesses; for the stand-in it is a profile round the
        outline of the avascular zone (PIT_FLAT, PIT_EDGE, PIT_RIM)."""
        g = self.grid
        outline = np.array(self.meta.get("avascular_zone_outline_deg_mm", []), dtype=float)
        fovea = np.array(self.meta.get("anat", {}).get("fovea", [0.0, 0.0]), dtype=float)
        index = (np.arange(g.n) + 0.5) * g.p
        x = g.left + index[None, :] - fovea[0]
        y = g.top - index[:, None] - fovea[1]
        radius = np.hypot(x, y)
        if outline.size:
            angle = np.rad2deg(np.arctan2(y, x)) % 360.0
            limit = np.interp(angle, np.append(outline[:, 0], 360.0), np.append(outline[:, 1], outline[0, 1]))
        else:
            limit = np.full_like(radius, 0.28)
        rho = radius / limit
        inner = PIT_EDGE * np.clip((rho - PIT_FLAT) / (1.0 - PIT_FLAT), 0.0, 1.0) ** 3
        outer = PIT_EDGE + (1.0 - PIT_EDGE) * np.clip((rho - 1.0) / (PIT_RIM - 1.0), 0.0, 1.0)
        return np.where(rho < 1.0, inner, outer).astype(np.float32)

    def signal(self, index: int, beam_fwhm_um: float, axis: int | None) -> np.ndarray:
        """Noise-free signal of layer `index` on the fine grid: beam, overlap law, flow response,
        integration over one A-scan along `axis` (1: x is the fast axis, 0: y, None: no integration)."""
        key = (index, round(beam_fwhm_um, 3), axis)
        if key not in self._signal_cache:
            layer = self.layers[index]
            sigma = beam_fwhm_um / 2.3548 / (1000.0 * self.grid.p)
            source = layer["weighted"] if layer["weighted"] is not None else layer["coverage"]
            o = ndi.gaussian_filter(source, sigma)  # share of the beam on moving blood, weighted by how it fills the depth cell
            if axis is not None and self.preset.scan_duty > 0:  # the beam moves along the fast axis while one A-scan is taken
                o = ndi.convolve1d(o, _kernel_box(self.preset.scan_duty * self.grid.sub), axis=axis, mode="nearest")
            s = overlap_law(np.clip(o, 0.0, 1.0), self.preset.overlap_b)
            self._signal_cache[key] = s.astype(np.float32)
        return self._signal_cache[key]

    def layers_of(self, slab: str) -> list[int]:
        wanted = {"superficial": (0,), "deep": (1,), "all": (0, 1)}[slab]
        return [i for i, layer in enumerate(self.layers) if layer["slab"] in wanted]

    def shallower(self, slab: str) -> list[int]:
        return [i for i, layer in enumerate(self.layers) if layer["slab"] == 0] if slab == "deep" else []


# ----------------------------------------------------------------------------- acquisition


DEFAULT_STRENGTHS = {
    "speckle": 1.0,
    "background": 1.0,
    "motion": 1.0,
    "row_gain": 1.0,
    "tails": 1.0,
    "shadow": 1.0,
    "signal": 0.0,  # signal strength of the scan: 0 the median scan of the preset; negative: weaker (log10 units of reflectance)
    "defocus_um": 0.0,  # added in quadrature to the beam
    "vignette": 0.0,  # loss of reflectance at the corners (log10 units)
    "tilt": 0.0,  # loss of reflectance from one edge to the other (log10 units)
    "tilt_angle": 0.0,
    "floaters": 0,  # number of shadows cast by opacities
    "blinks": 0,  # number of bands of B-scans without signal (per volume)
    "display_gain": 1.0,
    "processing": 1.0,  # the corrections of the device software that leave traces (B-scan offset removal); 0: none
}
# the acquisition without noise, motion, tails, shadows and processing traces: the display of the noise-free signal
QUIET = {"speckle": 0.0, "background": 0.0, "motion": 0.0, "row_gain": 0.0, "tails": 0.0, "shadow": 0.0, "processing": 0.0}


@dataclass
class Shot:
    preset: Preset
    seed: int
    strengths: dict
    images: dict  # slab -> uint8 (export grid)
    linear: dict  # slab -> float32 before the display curve (acquisition grid)
    clean: dict  # slab -> float32 noise-free signal of the slab, after smoothing (acquisition grid)
    parts: dict  # what acted where (acquisition grid)


def _rng(seed: int, stream: str) -> np.random.Generator:
    return np.random.default_rng([seed, sum(ord(c) * (i + 1) for i, c in enumerate(stream)) % (2**31)])


def _correlated_normal(rng: np.random.Generator, shape: tuple[int, int], sigma_slow: float, sigma_fast: float) -> np.ndarray:
    z = rng.standard_normal(shape)
    if sigma_slow > 0 or sigma_fast > 0:
        z = ndi.gaussian_filter(z, (sigma_slow, sigma_fast), mode="wrap")
        z /= z.std()
    return z


def _gamma_field(rng: np.random.Generator, shape: tuple[int, int], cv: float, corr: float, fast_axis: int, cells: np.ndarray | None = None) -> np.ndarray:
    """Gamma noise of mean 1 and coefficient of variation cv; neighbours along the fast axis correlate.

    cells: where given, every pixel shows the largest of that many independent values (the maximum
    projection through a vessel that is several depth cells thick); its mean then exceeds 1."""
    if cv <= 0:
        return np.ones(shape, dtype=np.float32)
    z = rng.standard_normal(shape)
    if corr > 0:
        # AR(1) along the fast axis through a Gaussian copula
        z = np.moveaxis(z, fast_axis, -1).copy()
        for i in range(1, z.shape[-1]):
            z[..., i] = corr * z[..., i - 1] + np.sqrt(1 - corr**2) * z[..., i]
        z = np.moveaxis(z, -1, fast_axis)
    k = 1.0 / cv**2
    u = np.clip(special.ndtr(z), 1e-12, 1 - 1e-12)
    if cells is not None:
        u = u ** (1.0 / np.maximum(cells, 1.0))
    return (special.gammaincinv(k, u) / k).astype(np.float32)


def background_field(rng: np.random.Generator, shape: tuple[int, int], b: Background, gain: np.ndarray | float, tissue: np.ndarray) -> np.ndarray:
    """Static noise of a slab (see Background). gain: factor from the signal strength (array or number)."""
    z = _correlated_normal(rng, shape, b.corr_slow, b.corr_fast)
    cells = b.cells + (b.cells_tissue - b.cells) * tissue
    u = np.clip(special.ndtr(z), 1e-9, 1 - 1e-9) ** (1.0 / np.maximum(cells, 1e-3))
    if b.family == "laplace":
        x = np.where(u >= 0.5, -np.log(2.0 * (1.0 - u)), np.log(2.0 * u))
    elif b.family == "normal":
        x = special.ndtri(u)
    else:
        raise ValueError(f"unknown family of background noise: {b.family}")
    level = 1.0 + (b.tissue - 1.0) * tissue**b.tissue_power
    return np.maximum(0.0, (b.offset + b.scale * x) * level * gain).astype(np.float32)


def background_gain(log10_reflectance: np.ndarray | float) -> np.ndarray | float:
    """Mean of the static noise against reflectance, relative to the median scan (Gao 2016, Eq. 1:
    Da = 5.60e-5 S - 0.0391 with S = 800 log10 R + const, 0.0207 at the mean S of 1067)."""
    return np.maximum(0.0, 1.0 + 800.0 * 5.60e-5 / 0.0207 * np.asarray(log10_reflectance))


def reflectance_map(preset: Preset, strengths: dict, seed: int) -> tuple[np.ndarray, dict]:
    """log10 of the reflectance relative to the median scan, on the acquisition grid, and its parts."""
    n = preset.pixels
    yy, xx = np.indices((n, n), dtype=np.float32)
    u, v = (xx - (n - 1) / 2) / (n / 2), (yy - (n - 1) / 2) / (n / 2)
    parts = {}
    total = np.full((n, n), float(strengths["signal"]), dtype=np.float32)
    if strengths["vignette"]:
        parts["vignette"] = -float(strengths["vignette"]) * np.clip((u**2 + v**2) / 2.0, 0, 1) ** 2
        total += parts["vignette"]
    if strengths["tilt"]:
        angle = float(strengths["tilt_angle"])
        ramp = (u * np.cos(angle) + v * np.sin(angle) + 1.0) / 2.0
        parts["tilt"] = -float(strengths["tilt"]) * np.clip(ramp, 0, 1)
        total += parts["tilt"]
    if strengths["floaters"]:
        rng = _rng(seed, "floaters")
        shadow = np.zeros((n, n), dtype=np.float32)
        for _ in range(int(strengths["floaters"])):
            cx, cy = rng.uniform(-0.9, 0.9, 2)
            length, width = rng.uniform(0.1, 0.6), rng.uniform(0.04, 0.2)
            angle, depth = rng.uniform(0, np.pi), rng.uniform(0.15, 0.7)
            a = (u - cx) * np.cos(angle) + (v - cy) * np.sin(angle)
            b = -(u - cx) * np.sin(angle) + (v - cy) * np.cos(angle)
            shadow = np.minimum(shadow, -depth * np.exp(-0.5 * ((a / length) ** 2 + (b / width) ** 2)))
        parts["floaters"] = shadow
        total += shadow
    return total, parts


def _events(preset: Preset, strength: float, seed: int, volume: int, blinks: int = 0) -> dict:
    """Motion of one volume: displacement of every B-scan (fine pixels), raised lines, band, blink."""
    n, m = preset.pixels, preset.motion
    rng = _rng(seed, f"motion{volume}")
    dx, dy = np.zeros(n), np.zeros(n)
    line = np.zeros(n, dtype=np.float32)
    small = np.zeros(n, dtype=np.float32)
    gain = np.ones(n, dtype=np.float32)
    blink = np.zeros(n, dtype=bool)
    fine_um = 1000.0 * preset.pitch_mm / 4
    if strength > 0:
        for position in np.sort(rng.integers(1, n - 1, rng.poisson(m.break_rate * strength))):
            dx[position:] = rng.normal(0, m.break_um) / fine_um
            dy[position:] = rng.normal(0, m.break_um) / fine_um
        for position in rng.integers(1, n - 1, rng.poisson(m.line_rate * strength)):
            strong = rng.random() < m.line_strong_share
            width = 2 if (strong and rng.random() < 0.2) else 1
            line[position : position + width] = rng.uniform(*(m.line_strong if strong else m.line_faint))
        if m.raise_share > 0 and m.raise_mean > 0:
            small = np.where(rng.random(n) < m.raise_share * min(strength, 1.0 / m.raise_share), rng.exponential(m.raise_mean, n), 0.0).astype(np.float32)
        if rng.random() < m.band_probability * strength:
            start, width = rng.integers(0, n - 10), rng.integers(8, max(9, n // 3))
            gain[start : start + width] = rng.uniform(*m.band_gain)
        if rng.random() < m.blink_probability * strength:
            start, width = rng.integers(0, n - 4), rng.integers(*m.blink_width)
            blink[start : start + width] = True
    if blinks > 0:
        blink_rng = _rng(seed, f"blink{volume}")
        for _ in range(int(blinks)):
            start, width = blink_rng.integers(0, n - 4), blink_rng.integers(*m.blink_width)
            blink[start : start + width] = True
    return {"dx": np.round(dx).astype(int), "dy": np.round(dy).astype(int), "line": line, "raise": small, "gain": gain, "blink": blink}


def _sample(fine: np.ndarray, grid: raster.Grid, events: dict, fast_axis: int) -> np.ndarray:
    """Values of a fine map at the A-scans of one volume, B-scan by B-scan with its displacement."""
    base = grid.sample_index()
    n = len(base)
    if fast_axis == 1:  # rows are B-scans
        rows = np.clip(base[:, None] + events["dy"][:, None], 0, grid.n - 1) + np.zeros((1, n), dtype=int)
        cols = np.clip(base[None, :] + events["dx"][:, None], 0, grid.n - 1)
    else:  # columns are B-scans
        rows = np.clip(base[:, None] + events["dy"][None, :], 0, grid.n - 1)
        cols = np.clip(base[None, :] + events["dx"][None, :], 0, grid.n - 1) + np.zeros((n, 1), dtype=int)
    return fine[rows, cols]


def _along(values: np.ndarray, fast_axis: int) -> np.ndarray:
    """A per-B-scan vector as an array that broadcasts over the volume."""
    return values[:, None] if fast_axis == 1 else values[None, :]


def render(scene: Scene, seed: int = 0, strengths: dict | None = None, slabs: tuple[str, ...] = SLABS) -> Shot:
    preset, grid = scene.preset, scene.grid
    st = {**DEFAULT_STRENGTHS, **(strengths or {})}
    n = preset.pixels
    shape = (n, n)
    beam = float(np.hypot(preset.beam_fwhm_um, st["defocus_um"]))
    log_r, reflect_parts = reflectance_map(preset, st, seed)
    flow_gain = 10.0 ** (preset.flow_amplitude_coupling * log_r)
    # a decorrelation signal is lost where the reflectance falls to the mask level (one decade below the median scan)
    flow_gain = flow_gain * np.clip((log_r + 1.0) / 0.5, 0.0, 1.0)
    bg_gain = background_gain(log_r) * st["background"]
    parts: dict = {"reflectance_log10": log_r, **reflect_parts}

    volumes = []
    for v in range(preset.volumes):
        fast_axis = 1 if v == 0 else 0
        events = _events(preset, st["motion"], seed, v, int(st["blinks"]) if v == 0 else 0)
        cv = preset.speckle_cv * np.sqrt(preset.volumes) * st["speckle"]
        signal, clean = {}, {}
        # blood above every A-scan, in units of 50 um: shadows below it, and the number of depth cells of
        # the angiogram through a thick vessel, over which the maximum projection takes its maximum
        thick = _sample(ndi.gaussian_filter(scene.blood_fine, beam / 2.3548 / (1000 * grid.p)), grid, events, fast_axis)
        cells = np.clip(50.0 * thick / preset.axial_fwhm_um, 1.0, 12.0) if preset.axial_fwhm_um > 0 else None
        for index in range(len(scene.layers)):
            s = _sample(scene.signal(index, beam, fast_axis), grid, events, fast_axis)
            clean[index] = s
            deep_cells = cells if scene.layers[index]["group"] == "large" else None
            xi = _gamma_field(_rng(seed, f"speckle{v}/{index}"), shape, cv, preset.speckle_corr, fast_axis, deep_cells)
            signal[index] = s * xi * flow_gain
        tissue = _sample(scene.tissue_fine, grid, events, fast_axis)
        shadow = np.exp(-preset.shadow * st["shadow"] * thick)
        row_gain = events["gain"] * (1.0 + preset.row_gain_sd * st["row_gain"] * _rng(seed, f"rowgain{v}").standard_normal(n)).astype(np.float32)
        volumes.append({"events": events, "fast_axis": fast_axis, "signal": signal, "clean": clean, "tissue": tissue, "shadow": shadow, "row_gain": row_gain, "cells": cells})

    def merged(make) -> np.ndarray:
        return np.mean([make(volume) for volume in volumes], axis=0).astype(np.float32)

    def smooth(a: np.ndarray) -> np.ndarray:
        return ndi.gaussian_filter(a, preset.smooth_px, mode="nearest") if preset.smooth_px > 0 else a

    linear, clean_out = {}, {}
    tissue = merged(lambda vol: vol["tissue"])
    shadow_map = merged(lambda vol: vol["shadow"])
    parts["shadow"] = shadow_map
    parts["white_lines"] = np.zeros(shape, dtype=np.float32)
    added = np.zeros(shape, dtype=np.float32)  # decorrelation added by bulk motion, mean over the merged volumes
    parts["displacement_um"] = np.zeros(shape, dtype=np.float32)
    parts["band_gain"] = np.ones(shape, dtype=np.float32)
    parts["blink"] = np.zeros(shape, dtype=bool)
    parts["volumes"] = [(vol["events"], vol["fast_axis"]) for vol in volumes]
    for vol in volumes:
        e, axis = vol["events"], vol["fast_axis"]
        parts["white_lines"] = np.maximum(parts["white_lines"], np.broadcast_to(_along(e["line"], axis), shape) / preset.volumes)
        if e["line"].any() or e["raise"].any():
            texture = _gamma_field(_rng(seed, f"line{axis}"), shape, 0.35, 0.0, axis)
            added += np.clip(_along(e["line"] + e["raise"], axis) * texture, 0.0, 1.0) / preset.volumes
        step = np.hypot(e["dx"], e["dy"]) * 1000.0 * grid.p
        parts["displacement_um"] = np.maximum(parts["displacement_um"], np.broadcast_to(_along(step, axis), shape))
        parts["band_gain"] = parts["band_gain"] * np.broadcast_to(_along(e["gain"], axis), shape) ** (1.0 / preset.volumes)
        parts["blink"] = parts["blink"] | np.broadcast_to(_along(e["blink"], axis), shape)

    def flow_of(slab: str, vol: dict, which: str) -> np.ndarray:
        """In situ flow of a slab in one volume (which: 'signal' with speckle, 'clean' without)."""
        own = scene.layers_of(slab)
        out = np.zeros(shape, dtype=np.float32)
        for index in own:
            value = vol[which][index]
            if slab == "deep" or (slab == "all" and scene.layers[index]["slab"] == 1):
                value = value * vol["shadow"]
            out = np.maximum(out, value)
        return out

    def tail_of(slab: str, vol: dict, v: int) -> np.ndarray:
        out = np.zeros(shape, dtype=np.float32)
        if preset.tail_weight * st["tails"] <= 0:
            return out
        for index in scene.shallower(slab):
            # like the vessel itself, its tail is the largest value over the depth cells that it runs through
            deep_cells = vol["cells"] if scene.layers[index]["group"] == "large" else None
            xi = _gamma_field(_rng(seed, f"tail{v}/{index}"), shape, preset.tail_speckle_cv * np.sqrt(preset.volumes) * st["speckle"], preset.speckle_corr, vol["fast_axis"], deep_cells)
            out = np.maximum(out, preset.tail_weight * st["tails"] * vol["clean"][index] * xi * flow_gain)
        return out

    def finish(vol: dict, value: np.ndarray) -> np.ndarray:
        """B-scan gain and blink of one volume."""
        e, axis = vol["events"], vol["fast_axis"]
        return np.where(_along(e["blink"], axis), 0.0, value * _along(vol["row_gain"], axis))

    def moved(value: np.ndarray) -> np.ndarray:
        """Bulk motion between the repeats: every value below that of free flow rises towards it."""
        if not added.any():
            return value
        # the decorrelation of static tissue rises; where the slab holds little tissue (the pit) there is little to rise
        return np.where((value < 1.0) & ~parts["blink"], value + added * tissue * (1.0 - value), value).astype(np.float32)

    wanted = set(slabs) | ({"superficial"} if "deep" in slabs else set())
    flow, tails = {}, {}
    for slab in SLABS:
        if slab not in wanted:
            continue
        flow[slab] = smooth(np.mean([finish(vol, flow_of(slab, vol, "signal")) for vol in volumes], axis=0).astype(np.float32))
        clean_out[slab] = smooth(merged(lambda vol, slab=slab: flow_of(slab, vol, "clean")))
        if slab == "deep":
            tails[slab] = smooth(np.mean([tail_of(slab, vol, v) for v, vol in enumerate(volumes)], axis=0).astype(np.float32))
    background = {}
    for slab in flow:
        # the shadow of a vessel dims the flow below it, not the static noise (in real deep slabs the grey level
        # under large vessels equals that beside them)
        background[slab] = background_field(_rng(seed, f"background/{slab}"), shape, preset.background[slab], bg_gain, tissue)
        background[slab] = np.where(parts["blink"], 0.0, background[slab])
    parts["row_raise"] = added

    for slab in flow:
        if slab != "deep":
            linear[slab] = moved(np.maximum(flow[slab], background[slab]))
            continue
        raw = np.maximum(np.maximum(flow[slab], tails[slab]), background[slab])
        linear["deep_raw"] = moved(raw)
        parts["replica"] = (tails[slab] > np.maximum(flow[slab], background[slab])) & (tails[slab] > 0)
        if preset.removal == "none":
            linear["deep"] = linear["deep_raw"]
            parts["replica_left"] = parts["replica"]
        elif preset.removal == "resolved":
            kept = np.where(flow[slab] > preset.removal_alpha * tails[slab], flow[slab], 0.0)
            residue = preset.removal_residue * tails[slab]
            linear["deep"] = moved(np.maximum(np.maximum(kept, residue), background[slab]))
            parts["replica_left"] = (residue > np.maximum(kept, background[slab])) & (residue > 0)
            parts["removed_flow"] = (flow[slab] > background[slab]) & (kept == 0) & (flow[slab] > 0.2)
        elif preset.removal == "subtract":
            above = linear["superficial"] if "superficial" in linear else np.maximum(flow["superficial"], background["superficial"])
            cut = preset.removal_alpha * preset.tail_weight * np.maximum(above - background["superficial"], 0.0)
            linear["deep"] = np.maximum(linear["deep_raw"] - cut, 0.0)
            parts["replica_left"] = parts["replica"] & (linear["deep"] > background[slab])
            parts["removed_flow"] = (flow[slab] > background[slab]) & (flow[slab] - cut < background[slab]) & (flow[slab] > 0.2)
        else:
            raise ValueError(f"unknown removal: {preset.removal}")
    if preset.row_offset_removal * st["processing"] > 0:
        for slab in list(linear):
            means = linear[slab].mean(axis=1)
            trend = ndi.gaussian_filter1d(means, 15.0, mode="nearest")
            linear[slab] = np.maximum(linear[slab] - preset.row_offset_removal * st["processing"] * (means - trend)[:, None], 0.0)
    if preset.unsharp_amount * st["processing"] > 0:
        for slab in list(linear):
            local = ndi.gaussian_filter(linear[slab], preset.unsharp_px, mode="nearest")
            linear[slab] = np.maximum(linear[slab] - preset.unsharp_amount * st["processing"] * local, 0.0)
    images = {slab: export(value, preset, "deep" if slab == "deep_raw" else slab, st["display_gain"]) for slab, value in linear.items() if slab in slabs or slab == "deep_raw"}
    return Shot(preset, seed, st, images, linear, clean_out, parts)


def export(linear: np.ndarray, preset: Preset, slab: str, display_gain: float = 1.0) -> np.ndarray:
    """Display curve, grey levels, export grid, file format: the exported picture (uint8)."""
    d = preset.display[slab]
    value = np.clip((linear * display_gain - d.black) / (d.white - d.black), 0.0, 1.0) ** d.gamma
    if d.levels < 256:
        value = np.round(value * (d.levels - 1)) / (d.levels - 1)
    grey = np.round(255.0 * value).astype(np.uint8)
    if preset.export_pixels != preset.pixels:
        grey = np.asarray(Image.fromarray(grey).resize((preset.export_pixels, preset.export_pixels), Image.BICUBIC))
    if d.jpeg_quality:
        buffer = io.BytesIO()
        Image.fromarray(grey).convert("RGB").save(buffer, "JPEG", quality=d.jpeg_quality)
        buffer.seek(0)
        grey = np.asarray(Image.open(buffer).convert("L"))
    return grey


def with_preset(preset: Preset, **changes) -> Preset:
    return replace(preset, **changes)
