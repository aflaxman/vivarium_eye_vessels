"""Volumes of a simulated OCT angiography scan with the truth in every voxel (experiment 3D-2).

An eye is a network of the package vivarium_eye_vessels in its exchange format: the field of
3 mm at the fovea, with all its capillary beds. Its volume has 300 x 300 A-scans, 10 um apart,
and 24 samples of 10 um in depth, from the inner surface of the retina downward; arrays are
(sample, row, column).

What comes from the package: the lumens and their cells of 5 um as the beam of the preset
``plex_3mm_matched`` reads them, the looks that an A-scan sees, the gaps of thin vessels, the law
of the speckle, and the truth in depth, which is a rule applied to the network alone.

What is ASSUMED, all of it, is what happens along depth: the shape and width of the blur, the
grain of the speckle, the false signal that a vessel leaves below itself (the *tail*), the noise
of a sample, and how the three are put together. Nobody has measured these on a clinical device.
So there are families of them (``data.FAMILIES``):

``random``  every scan draws its numbers anew within wide ranges;
``held``    the family of the test. Its FORMS are other ones, which ``random`` never draws: the
            blur trails downward and sums what it covers, the tail has one weight for every
            vessel, does not fade and is as bright as its layer, a look has a Weibull law and the
            noise a normal one, and signals add up;
``fixed``   one set of numbers of the forms of ``random``.
"""

from __future__ import annotations

import hashlib
import math
import pickle
from pathlib import Path

import numpy as np
from scipy import ndimage
from scipy.special import ndtr

from data import FAMILIES
from vivarium_eye_vessels.octa import acquire, presets, raster, scene, surfaces, truth

SAMPLES, SCANS, SAMPLE_UM, PITCH_UM = 24, 300, 10.0, 10.0
CELLS_A_SAMPLE = int(SAMPLE_UM / raster.DZ_UM)
PRESET = presets.PRESETS["plex_3mm_matched"]
WHITE_V = 1.3  # a byte is 255 here; free flow reads about 1
WIDE_UM = 10.0  # a vessel of this lumen or more is a wide one
TAIL_AT_35_UM, MOST_TAIL = 0.61, 0.95
# the brightness of the tissue by the layer (truth.VOLUMES: 0 above the inner surface, 1 nerve
# fibres, 2 ganglion cells, 3 inner plexiform, 4 inner nuclear, 5 outer plexiform, 6 on below)
LAYER_BRIGHTNESS = (1.0, 1.0, 0.6, 0.8, 0.35, 0.8, 0.3, 0.3, 0.3, 0.3, 0.3, 0.3)
STREAMS = {"numbers": 0, "flow": 1, "tail": 2, "noise": 3}


def _log_uniform(u: float, low: float, high: float) -> float:
    return low * (high / low) ** u


def physics(eye: int, scan: int, family: str) -> dict:
    """Everything that is drawn for the scan ``scan`` of an eye in a family. All numbers are
    drawn in one order in every family, used or not."""
    g = np.random.default_rng([eye, scan, FAMILIES[family], STREAMS["numbers"]])
    u = g.random(16)
    noise = _log_uniform(u[0], 0.02, 0.10)
    if family == "random":
        return {
            "gather": "max", "width_um": _log_uniform(u[1], 9.0, 40.0), "trail_um": 0.0,
            "grain_um": _log_uniform(u[2], 5.0, 40.0), "law": ("lognormal", 1),
            "tail": "by calibre", "tail_m": 0.3 + 1.5 * u[3],
            "tail_calibre_um": _log_uniform(u[4], 7.5, 100.0),
            "fade_um": math.inf if u[5] < 0.2 else _log_uniform(u[6], 15.0, 3000.0),
            "noise_v": noise, "noise_law": "laplace",
            "noise_r": 0.0 if u[7] < 0.2 else 0.9 * u[8], "noise_p": 1.0 + 0.75 * u[9],
            "compose": "largest" if u[10] < 0.5 else "sum", "by_layer": False,
        }  # fmt: skip
    if family == "held":
        return {
            "gather": "sum", "width_um": 9.0 + 18.0 * u[1], "trail_um": 3.0 + 9.0 * u[11],
            "grain_um": _log_uniform(u[2], 5.0, 40.0), "law": ("weibull", 2),
            "tail": "one weight", "tail_m": 0.6 + 0.8 * u[3], "tail_calibre_um": 0.0,
            "fade_um": math.inf, "noise_v": noise, "noise_law": "normal",
            "noise_r": 0.9 * u[8], "noise_p": 1.0 + 0.75 * u[9],
            "compose": "sum", "by_layer": True,
        }  # fmt: skip
    if family == "fixed":
        return {
            "gather": "max", "width_um": 20.0, "trail_um": 0.0, "grain_um": 12.8,
            "law": ("lognormal", 1), "tail": "by calibre", "tail_m": 1.0,
            "tail_calibre_um": 30.0, "fade_um": 930.0, "noise_v": 0.045,
            "noise_law": "laplace", "noise_r": 0.6, "noise_p": 1.25,
            "compose": "largest", "by_layer": False,
        }  # fmt: skip
    raise ValueError(f"A family is one of {list(FAMILIES)}; got {family!r}.")


def pooled(volume: np.ndarray, first_cell: int) -> np.ndarray:
    """Cells of 5 um, the first of them the number ``first_cell``, as (sample, cells of the
    sample, row, column); 0 where the volume has no cell."""
    whole = np.zeros((SAMPLES * CELLS_A_SAMPLE, *volume.shape[1:]), dtype=volume.dtype)
    low, high = max(first_cell, 0), min(first_cell + len(volume), len(whole))
    whole[low:high] = volume[low - first_cell : high - first_cell]
    return whole.reshape(SAMPLES, CELLS_A_SAMPLE, *volume.shape[1:])


def under_a_vessel(vessel: np.ndarray, calibre_um: np.ndarray, least_um: float) -> np.ndarray:
    """The voxels that lie in an A-scan below a vessel of the lumen ``least_um`` or more, with at
    least one sample without a vessel between."""
    above = np.logical_or.accumulate(vessel & (calibre_um >= least_um), axis=0)
    free_below = np.logical_or.accumulate(above & ~vessel, axis=0)
    under = np.zeros_like(vessel)
    under[1:] = free_below[:-1]
    return under


class Eye:
    """One eye: its truth, and the cells of its vessels as the A-scans read them."""

    def __init__(self, path: str | Path, number: int) -> None:
        nodes, segments, meta, grid = pickle.loads(Path(path).read_bytes())
        self.number = number
        centre = tuple(float(v) for v in meta["field"]["centre"])
        made = truth.volume(nodes, segments, meta, grid, centre, 3.0, SCANS)
        first = int(made["first_cell"][0])
        lost = (made["vessel"][: max(-first, 0)] > 0).sum()
        lost += (made["vessel"][SAMPLES * CELLS_A_SAMPLE - first :] > 0).sum()
        self.outside = int(lost)  # voxels of 5 um of vessels above or below the volume
        calibre = pooled(np.where(made["vessel"] > 0, made["calibre_um"], 0.0), first)
        thicker = calibre.argmax(axis=1)[:, None]
        self.vessel = (pooled(made["vessel"], first) > 0).any(axis=1)
        self.calibre_um = calibre.max(axis=1).astype(np.float32)
        self.kind = np.take_along_axis(pooled(made["kind"], first), thicker, axis=1)[:, 0]
        self.kind = np.where(self.vessel, self.kind, 0).astype(np.uint8)
        self.layer = pooled(made["layer"], first).max(axis=1)
        self.under = under_a_vessel(self.vessel, self.calibre_um, 0.0)
        self.under_wide = under_a_vessel(self.vessel, self.calibre_um, WIDE_UM)
        built = scene.build_scene(
            nodes, segments, meta, surfaces.from_layer_grid(grid), PRESET, centre
        )
        self.sampled = acquire.cells_at_a_scans(built, PRESET.beam_fwhm_um, 0)
        # the calibre that a tail goes by reaches as far as the beam does: one voxel about
        self.calibre_near = ndimage.maximum_filter(self.calibre_um, size=3, mode="nearest")


def axial_weights(cells: np.ndarray, width_um: float, trail_um: float) -> np.ndarray:
    """How much a cell, by its number, gives to every sample (samples, cells): a Gaussian of the
    full width ``width_um`` at half maximum about the centre of the cell, trailing downward by
    an exponential of the length ``trail_um``; the largest value is 1."""
    reach, sigma = np.arange(-120.0, 200.5, 0.5), width_um / math.sqrt(8 * math.log(2))
    shape = np.exp(-0.5 * (reach / sigma) ** 2)
    if trail_um > 0:
        shape = np.convolve(shape, np.exp(-np.arange(0.0, 100.0, 0.5) / trail_um))[: len(reach)]
        reach = reach - reach[shape.argmax()]
    shape = shape / shape.max()
    below = SAMPLE_UM * (np.arange(SAMPLES) + 0.5)[:, None] - raster.DZ_UM * (cells + 0.5)
    return np.interp(below, reach, shape, left=0.0, right=0.0), float(np.trapezoid(shape, reach))


def alike_along_depth(normals: np.ndarray, alike: np.ndarray) -> np.ndarray:
    """Standard normal numbers mixed over the samples so that two samples d apart have the
    correlation ``alike[d]``."""
    apart = np.abs(np.arange(SAMPLES)[:, None] - np.arange(SAMPLES))
    values, vectors = np.linalg.eigh(alike[apart])
    mixer = vectors * np.sqrt(np.clip(values, 0.0, None))
    mixer /= np.sqrt((mixer**2).sum(axis=1, keepdims=True))
    return np.tensordot(mixer.astype(np.float32), normals, axes=(1, 0))


def speckle_normals(generator: np.random.Generator, grain_um: float) -> np.ndarray:
    """Normal numbers for the speckle: alike from A-scan to A-scan of a row as those of the
    preset, and along depth over ``grain_um``."""
    normals = generator.standard_normal((SAMPLES, SCANS, SCANS), dtype=np.float32)
    sigma = 0.5 / math.sqrt(-math.log(PRESET.speckle_corr))
    normals = ndimage.gaussian_filter1d(normals, sigma, axis=2, mode="wrap")
    normals /= normals.std()
    apart = SAMPLE_UM * np.arange(SAMPLES)
    with np.errstate(under="ignore"):
        return alike_along_depth(normals, np.exp(-((apart / grain_um) ** 2)))


def noise_of(generator: np.random.Generator, p: dict) -> np.ndarray:
    """The noise of every voxel, V: below 0 for about two voxels in three, which read 0."""
    normals = generator.standard_normal((SAMPLES, SCANS, SCANS), dtype=np.float32)
    if p["noise_r"] > 0:
        apart = np.arange(SAMPLES, dtype=float)
        with np.errstate(under="ignore"):
            normals = alike_along_depth(normals, p["noise_r"] ** (apart ** p["noise_p"]))
    if p["noise_law"] == "laplace":
        share = np.clip(ndtr(normals), 1e-7, 1 - 1e-7)
        side = np.where(share < 0.5, np.log(2 * share), -np.log(2 * (1 - share)))
        normals = side / math.sqrt(2.0)
    return np.clip(p["noise_v"] * (normals - 0.4), 0.0, None).astype(np.float32)


def scan(eye: Eye, number: int, family: str) -> dict:
    """The scan ``number`` of an eye in a family: ``volume`` (bytes), ``shown`` (which voxels
    with a vessel hold a signal of it in this scan), ``physics`` and the parts in V."""
    p = physics(eye.number, number, family)
    seed = [eye.number, number, FAMILIES[family]]
    streams = {n: np.random.default_rng(seed + [s]) for n, s in STREAMS.items()}
    gap_seed = 1000 * (1000 * FAMILIES[family] + number) + eye.number
    sampled = acquire.with_gaps(eye.sampled, PRESET.gaps, gap_seed, 0)
    cells, above = sampled.cells, np.zeros((SCANS, SCANS))
    weights, area_um = axial_weights(cells, p["width_um"], p["trail_um"])
    signal = np.zeros((SAMPLES, SCANS, SCANS), dtype=np.float32)
    looks, own = np.zeros_like(signal), np.zeros_like(signal)
    for i, k in enumerate(cells):
        lumen, of_lumen = sampled.lumen[i].astype(float), sampled.looks[i]
        seen = acquire.looks_seen(lumen, of_lumen, above, PRESET.looks_max)
        above += lumen * of_lumen
        value = np.where(seen > 0, sampled.signal[i], 0.0).astype(np.float32)
        if 0 <= k < SAMPLES * CELLS_A_SAMPLE:
            np.maximum(own[k // CELLS_A_SAMPLE], value, out=own[k // CELLS_A_SAMPLE])
        for s in np.flatnonzero(weights[:, i] > 1e-3):
            part = np.float32(weights[s, i]) * value
            if p["gather"] == "max":
                np.maximum(signal[s], part, out=signal[s])
            else:
                signal[s] += part * np.float32(raster.DZ_UM / area_um)
            looks[s] += np.float32(weights[s, i]) * seen.astype(np.float32)
    law, pairs = p["law"]
    unit = presets.looks_gain(PRESET.speckle_cv, PRESET.looks_max, law, pairs)
    looks = np.minimum(looks, PRESET.looks_max)

    def speckled(clean: np.ndarray, of: np.ndarray, stream: str) -> np.ndarray:
        look = acquire.largest_look(
            speckle_normals(streams[stream], p["grain_um"]), of, PRESET.speckle_cv, law, pairs
        )
        flow = np.where((clean > 0) & (of > 0), clean * look / unit, 0.0)
        return ndimage.gaussian_filter(
            flow, (0, PRESET.smooth_px, PRESET.smooth_px), mode="nearest"
        ).astype(np.float32)

    # the tail: in every sample the strongest of what the samples above it throw down
    if p["tail"] == "by calibre":
        rise = p["tail_calibre_um"]
        of_calibre = np.expm1(-eye.calibre_near / rise) / math.expm1(-35.0 / rise)
        weight = np.minimum(TAIL_AT_35_UM * p["tail_m"] * of_calibre, MOST_TAIL)
    else:
        weight = min(TAIL_AT_35_UM * p["tail_m"], MOST_TAIL) * (signal > 0)
    thrown, of_source = weight * signal, looks
    tail, tail_looks = np.zeros_like(signal), np.zeros_like(signal)
    kept = math.exp(-SAMPLE_UM / p["fade_um"])
    for s in range(1, SAMPLES):
        fades = tail[s - 1] * np.float32(kept)
        ours = thrown[s - 1] * np.float32(kept) > fades
        tail[s] = np.where(ours, thrown[s - 1] * np.float32(kept), fades)
        tail_looks[s] = np.where(ours, of_source[s - 1], tail_looks[s - 1])
    if p["by_layer"]:
        tail = tail * np.array(LAYER_BRIGHTNESS, dtype=np.float32)[eye.layer]
    flow = speckled(signal, looks, "flow")
    tail = speckled(tail, tail_looks, "tail")
    noise = noise_of(streams["noise"], p)
    v = np.maximum(np.maximum(flow, tail), noise) if p["compose"] == "largest" else None
    v = flow + tail + noise if v is None else v
    near = ndimage.maximum_filter(own, size=(1, 3, 3), mode="nearest")
    return {
        "volume": np.clip(np.rint(v * 255.0 / WHITE_V), 0, 255).astype(np.uint8),
        "shown": eye.vessel & (near >= 0.05),
        "physics": p,
        "flow": flow,
        "tail": tail,
        "noise": noise,
    }


def digest(*arrays: np.ndarray) -> str:
    """One SHA-256 of arrays."""
    h = hashlib.sha256()
    for a in arrays:
        h.update(str((a.dtype, a.shape)).encode() + a.tobytes())
    return h.hexdigest()
