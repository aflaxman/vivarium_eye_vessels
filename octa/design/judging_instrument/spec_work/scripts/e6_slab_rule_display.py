"""Experiment E6: the slab rule of Triton and PLEX Elite and the display of each slab.

A copy of e5_device_beading.py with three changes: (1) a PLEX Elite 3 mm configuration (300 px, one volume,
slabs by the Zeiss rule on the bed-coded networks: superficial to 140 um, deep 140 to 200 um; and a variant
cut as AngioVue); (2) a display gain per slab (E6_DEEP_GAIN) applied to the deep picture before the display;
(3) a local background subtraction before the display (E6_LOCAL = "amount,sigma_px") and a black level
(E6_BLACK, share of the white level), as the thin-volume design has them for PLEX Elite.

Original text of E5 follows.

Experiment E5: the core chain of E3 for another device (Triton 3 mm) and with a beading term.

A copy of e3_core_chain.py with three changes: (1) the device is a configuration (pattern, volumes, slab
cut, interscan time, smoothing, display percentile, JPEG); (2) the speckle of a voxel has the log-variance
sd_s^2 + w sd_b^2, where w is the share of the voxel's noise-free signal that comes from vessels thinner
than 10 um (red-cell granularity of capillaries); (3) specs are "label:cv:corr_um:bead_cv[:flow]".

Original text of E3 follows.

Experiment E3: a small implementation of the core chain that the specification picks.

Not a prototype of the instrument: only the steps that decide how bright a capillary is against a wide
vessel and how grainy each is, so that the pick can be measured before it is written down.

  network (exchange format, bed-coded as the measuring judge rendered it)
  -> occupancy of depth cells of 5 um on a fine grid of a quarter of the A-scan pitch
     (a cell is covered where the vertical line through the fine pixel passes through lumen inside the cell)
  -> beam (Gaussian, 8.6 um FWHM) and the travel of the beam during an A-scan, per cell
  -> the overlap law per cell in the plane: s = o / (B (1 - o) + o), B = 0.32 (no axial dilution)
  -> sampling at the A-scans of two volumes (fast axis x, fast axis y)
  -> speckle per cell and A-scan (log-normal, mean 1, coefficient of variation c, correlated in depth over
     `corr_um` and along the fast axis), static noise per cell (exponential), the larger of the two
  -> maximum over the cells of a slab, mean of the two volumes, smoothing, display
  -> pictures of 304 x 304 px, measured with the judge's measures.py

    python e5_device_beading.py DEVICE NET OUT_DIR "label:c:corr_um:bead_cv[:flow]" ...

Reads the judge's cached network tables and code only; writes pictures and one JSON under OUT_DIR.
"""
from __future__ import annotations

import json
import os
import resource
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from scipy.signal import lfilter

CODE = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/judging_instrument/measure_code")
sys.path.insert(0, str(CODE))
import measure_run as mr  # noqa: E402
import render_lib as rl  # noqa: E402

DEVICES = {
    "angiovue_3mm": {"pixels": 304, "volumes": 2, "slabs": {"superficial": (-10.0, 102.0), "deep": (102.0, 190.0), "all": (-10.0, 190.0)}, "tau_ms": 5.0, "smooth_px": 0.5, "p99_grey": 209.0, "jpeg": None},
    # the judge's cut of the thin volume's Triton slabs on the bed-coded networks: 126.6 and 181.2 um
    "triton_3mm": {"pixels": 320, "volumes": 1, "slabs": {"superficial": (-10.0, 126.6), "deep": (126.6, 181.2), "all": (-10.0, 181.2)}, "tau_ms": 3.7, "smooth_px": 0.55, "p99_grey": 239.0, "jpeg": 75},
    # the same device with the superficial slab cut as AngioVue's (two beds), to see what the slab rule does
    "plex_3mm": {"pixels": 300, "volumes": 1, "slabs": {"superficial": (-10.0, 140.0), "deep": (140.0, 200.0), "all": (-10.0, 200.0)}, "tau_ms": 3.5, "smooth_px": 0.58, "p99_grey": 215.0, "jpeg": None},
    "plex_3mm_2beds": {"pixels": 300, "volumes": 1, "slabs": {"superficial": (-10.0, 102.0), "deep": (102.0, 190.0), "all": (-10.0, 190.0)}, "tau_ms": 3.5, "smooth_px": 0.58, "p99_grey": 215.0, "jpeg": None, "measure_as": "plex_3mm"},
    "triton_3mm_2beds": {"pixels": 320, "volumes": 1, "slabs": {"superficial": (-10.0, 102.0), "deep": (102.0, 190.0), "all": (-10.0, 190.0)}, "tau_ms": 3.7, "smooth_px": 0.55, "p99_grey": 239.0, "jpeg": 75, "measure_as": "triton_3mm"},
}
DEVICE = sys.argv[1]
CONFIG = DEVICES[DEVICE]
del sys.argv[1]
FIELD_MM = 3.0
PIXELS = CONFIG["pixels"]
FINE = 4  # fine pixels per A-scan
MARGIN = 8 * FINE  # fine pixels round the field
BEAM_FWHM_UM = 8.6
SCAN_DUTY = 0.85
OVERLAP_B = float(os.environ.get("E5_B", "0.32"))
Z0_UM, DZ_UM, CELLS = -10.0, 5.0, 42  # depth cells from 10 um above the ILM to 200 um below it
SLABS = CONFIG["slabs"]
SMOOTH_PX = CONFIG["smooth_px"]
NOISE_SCALE = 0.0084  # mean of the exponential noise of one cell, plateau = 1
ALPHA_PER_MS, TAU_MS, V_REF = 2.0, CONFIG["tau_ms"], 1.3
BEAD_LUMEN_UM = 10.0
GAP_DEPTH = float(os.environ.get("E5_GAP_DEPTH", "0.7"))
CELL_FREE_UM = 0.9


def occupancy(nodes, segments, shrink_um: float, flow: bool):
    """Coverage (0..255) of every depth cell on the fine grid; with `flow`, also the coverage weighted
    by the flow response of the segment (speed of the red cells)."""
    f_um = 1000.0 * FIELD_MM / PIXELS / FINE
    n = PIXELS * FINE + 2 * MARGIN
    cover = np.zeros((CELLS, n, n), dtype=np.uint8)
    moving = np.zeros((CELLS, n, n), dtype=np.uint8) if flow else None
    big = np.zeros((CELLS, n, n), dtype=np.uint8)  # moving coverage of vessels of BEAD_LUMEN_UM and more
    a, b = segments["a"].to_numpy(), segments["b"].to_numpy()
    x, y, z = (nodes[c].to_numpy(float) for c in ("x", "y", "depth"))
    half = FIELD_MM / 2.0
    ax, bx = (x[a] + half) * 1000.0 / f_um + MARGIN, (x[b] + half) * 1000.0 / f_um + MARGIN
    ay, by = (half - y[a]) * 1000.0 / f_um + MARGIN, (half - y[b]) * 1000.0 / f_um + MARGIN
    az, bz = z[a] * 1000.0, z[b] * 1000.0
    radius_um = segments["radius"].to_numpy(float) * 1000.0 - shrink_um
    weight = np.ones(len(a))
    if flow:
        speed = segments["speed"].to_numpy(float)
        full = segments["radius"].to_numpy(float) * 1000.0
        red = np.abs(speed) * (full / np.maximum(full - CELL_FREE_UM, 0.5)) ** 2  # speed of the red-cell column
        weight = np.where(np.isfinite(speed), 1.0 - np.exp(-ALPHA_PER_MS * TAU_MS * red / V_REF), 1.0)
    drawn = 0
    for i in range(len(a)):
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
        cov = np.clip(r - dist + 0.5, 0.0, 1.0)
        mask = cov > 0
        if not mask.any():
            continue
        zc = az[i] + t * (bz[i] - az[i])
        h = np.sqrt(np.maximum(r_um * r_um - (dist * f_um) ** 2, 0.0))
        klo = np.floor((zc - h - Z0_UM) / DZ_UM).astype(int)
        khi = np.floor((zc + h - Z0_UM) / DZ_UM).astype(int)
        value = np.round(cov * 255.0).astype(np.uint8)
        wvalue = np.round(cov * weight[i] * 255.0).astype(np.uint8) if flow else None
        for k in range(max(int(klo[mask].min()), 0), min(int(khi[mask].max()), CELLS - 1) + 1):
            m = mask & (klo <= k) & (khi >= k)
            if m.any():
                sub = cover[k, y0:y1, x0:x1]
                np.maximum(sub, value * m, out=sub)
                if flow:
                    sub = moving[k, y0:y1, x0:x1]
                    np.maximum(sub, wvalue * m, out=sub)
                if 2.0 * r_um >= BEAD_LUMEN_UM:
                    sub = big[k, y0:y1, x0:x1]
                    np.maximum(sub, (wvalue if flow else value) * m, out=sub)
        drawn += 1
    return cover, moving, big, drawn


def sample(fine: np.ndarray) -> np.ndarray:
    """Values at the A-scan centres: mean of the four fine pixels round each centre."""
    c = fine[MARGIN:-MARGIN, MARGIN:-MARGIN]
    return 0.25 * (c[1::FINE, 1::FINE] + c[2::FINE, 1::FINE] + c[1::FINE, 2::FINE] + c[2::FINE, 2::FINE])


def signals(cover: np.ndarray, moving: np.ndarray | None, big: np.ndarray) -> list[tuple[np.ndarray, np.ndarray]]:
    """Noise-free signal of every cell at the A-scans, for the x-fast and the y-fast volume."""
    f_um = 1000.0 * FIELD_MM / PIXELS / FINE
    sigma = BEAM_FWHM_UM / 2.3548 / f_um
    sweep = SCAN_DUTY * FINE  # travel of the beam during one A-scan, fine pixels
    fast = float(np.hypot(sigma, sweep / np.sqrt(12.0)))
    out = []
    for fast_axis in (1, 0)[: CONFIG["volumes"]]:
        s = np.zeros((CELLS, PIXELS, PIXELS), dtype=np.float32)
        share = np.zeros((CELLS, PIXELS, PIXELS), dtype=np.float32)
        sig = (sigma, fast) if fast_axis == 1 else (fast, sigma)
        for k in range(CELLS):
            if not cover[k].any():
                continue
            o = ndi.gaussian_filter(cover[k].astype(np.float32) / 255.0, sig, mode="constant")
            og = o if moving is None else ndi.gaussian_filter(moving[k].astype(np.float32) / 255.0, sig, mode="constant")
            denominator = OVERLAP_B * (1.0 - o) + o + 1e-12
            s[k] = sample(og / denominator)
            if big[k].any():
                s_big = sample(ndi.gaussian_filter(big[k].astype(np.float32) / 255.0, sig, mode="constant") / denominator)
                share[k] = np.clip(1.0 - s_big / np.maximum(s[k], 1e-6), 0.0, 1.0)
            else:
                share[k] = 1.0
        out.append((s, share))
    return out


def acquire(sig: list, cv: float, corr_um: float, rho: float, seed: int, bead_cv: float = 0.0) -> dict[str, np.ndarray]:
    """Speckle and noise per cell, maximum over the cells of each slab, mean of the two volumes."""
    centre = Z0_UM + DZ_UM * (np.arange(CELLS) + 0.5)
    slabs = {name: np.zeros((PIXELS, PIXELS), dtype=np.float64) for name in SLABS}
    for volume, (s, share) in enumerate(sig):
        rng = np.random.default_rng([seed, volume])
        fast_axis = 2 if volume == 0 else 1
        if cv > 0 or bead_cv > 0:
            zf = rng.standard_normal(s.shape).astype(np.float32)
            if corr_um > 0:
                w = corr_um / 2.3548 / DZ_UM
                zf = ndi.gaussian_filter1d(zf, w, axis=0, mode="wrap")
                zf /= zf.std()
            if rho > 0:
                zf = lfilter([np.sqrt(1.0 - rho * rho)], [1.0, -rho], zf, axis=fast_axis).astype(np.float32)
                zf /= zf.std()
            # bead_cv > 0: more speckle variance on capillary voxels (first form tried);
            # bead_cv < 0: gaps: a capillary voxel is dimmed to (1 - GAP_DEPTH) with probability -bead_cv (second form)
            variance = np.log(1.0 + cv * cv) + share * np.log(1.0 + max(bead_cv, 0.0) ** 2)
            sd = np.sqrt(variance)
            value = s * np.exp(sd * zf - 0.5 * variance)
            if bead_cv < 0:
                gap = rng.random(s.shape) < -bead_cv
                value = value * (1.0 - share * GAP_DEPTH * gap)
        else:
            value = s.copy()
        value = np.maximum(value, NOISE_SCALE * rng.exponential(size=s.shape).astype(np.float32))
        for name, (top, bottom) in SLABS.items():
            pick = (centre >= top) & (centre < bottom)
            slabs[name] += value[pick].max(axis=0) / len(sig)
    return slabs


def pictures(slabs: dict[str, np.ndarray]) -> tuple[dict[str, np.ndarray], float]:
    smooth = {name: ndi.gaussian_filter(v, SMOOTH_PX, mode="nearest") for name, v in slabs.items()}
    deep_gain = float(os.environ.get("E6_DEEP_GAIN", "1"))
    if "deep" in smooth:
        smooth["deep"] = smooth["deep"] * deep_gain
    local = os.environ.get("E6_LOCAL", "")
    if local:
        amount, sigma_px = (float(x) for x in local.split(","))
        smooth = {name: np.maximum(v - amount * ndi.gaussian_filter(v, sigma_px, mode="nearest"), 0.0) for name, v in smooth.items()}
    black = float(os.environ.get("E6_BLACK", "0"))
    if black > 0:
        level = black * float(np.percentile(smooth["superficial"], 99.0))
        smooth = {name: np.maximum(v - level, 0.0) for name, v in smooth.items()}
    # E5_CEILING_AT: the display has a ceiling (Triton: grey 240) that the given percentile of the picture reaches
    ceiling_at = float(os.environ.get("E5_CEILING_AT", "0"))
    if ceiling_at > 0:
        white = float(np.percentile(smooth["superficial"], ceiling_at)) * 255.0 / CONFIG["p99_grey"]
        out = {name: np.clip(np.round(255.0 * v / white), 0, CONFIG["p99_grey"] + 1).astype(np.uint8) for name, v in smooth.items()}
    else:
        white = float(np.percentile(smooth["superficial"], 99.0)) * 255.0 / CONFIG["p99_grey"]  # 99th percentile at the real one
        out = {name: np.clip(np.round(255.0 * v / white), 0, 255).astype(np.uint8) for name, v in smooth.items()}
    if CONFIG["jpeg"]:
        import io

        for name, img in out.items():
            buffer = io.BytesIO()
            Image.fromarray(img).convert("RGB").save(buffer, "JPEG", quality=CONFIG["jpeg"])
            buffer.seek(0)
            out[name] = np.asarray(Image.open(buffer).convert("L"))
    return out, white


KEYS = ["V", "grey_p50", "grey_p50_rel", "grey_p99", "ridge_brightness_rel", "ridge_brightness_p10_rel", "ridge_brightness_p90_rel", "ridge_beading_cv", "ridge_beading_r1", "wide_grain_cv", "wide_grain_r1", "ridge_fwhm_um", "ridge_gap_rel", "wide_fwhm_um", "wide_edge_10_90_um", "density", "skeleton_mm_per_mm2", "ridge_mm_per_mm2", "zone_mean_rel", "zone_sd_rel", "zone_black_share", "zone_area_mm2", "acf_x1", "acf_x2", "grey_black_share", "grey_p05_rel", "grey_p95_rel"]  # fmt: skip


def main() -> None:
    net, out_dir = sys.argv[1], Path(sys.argv[2])
    out_dir.mkdir(parents=True, exist_ok=True)
    tag = f"B{OVERLAP_B:g}_ceil{os.environ.get('E5_CEILING_AT', '0')}_gain{os.environ.get('E6_DEEP_GAIN', '1')}_local{os.environ.get('E6_LOCAL', 'none').replace(',', '-')}_black{os.environ.get('E6_BLACK', '0')}"
    result_path = out_dir / f"e6_{DEVICE}_{tag}_{net}.json"
    results = json.loads(result_path.read_text()) if result_path.exists() else {}
    nodes, segments, meta = rl.network(net)
    nodes = nodes.reset_index(drop=True)
    built: dict = {}
    for spec in sys.argv[3:]:
        parts = spec.split(":")
        label, cv, corr, bead = parts[0], float(parts[1]), float(parts[2]), float(parts[3])
        shrink = 0.0
        flow = len(parts) > 4 and parts[4] == "flow"
        if label in results:
            continue
        start = time.time()
        key = (shrink, flow)
        if key not in built:
            built.clear()
            cover, moving, big, drawn = occupancy(nodes, segments, shrink, flow)
            built[key] = (signals(cover, moving, big), drawn, float((cover.max(axis=0) > 127).mean()))
            del cover, moving, big
        sig, drawn, lumen_fraction = built[key]
        per_seed = []
        for seed in (1, 2):
            slabs = acquire(sig, cv, corr, 0.15 if cv > 0 else 0.0, seed, bead)
            pics, white = pictures(slabs)
            for name, img in pics.items():
                Image.fromarray(img).save(out_dir / f"{DEVICE}_{tag}__{net}__{label}__s{seed}__{name}.png")
            measured = mr.measure_scan({k: v.astype(np.float32) for k, v in pics.items()}, 1000.0 * FIELD_MM / PIXELS, CONFIG.get("measure_as", DEVICE))
            per_seed.append({"white": white, **{slab: {k: m.get(k) for k in KEYS} for slab, m in measured.items()}})
        entry = {"cv": cv, "corr_um": corr, "bead_cv": bead, "flow": flow, "segments_drawn": drawn, "lumen_area_fraction_all_cells": lumen_fraction, "seeds": per_seed}
        for slab in SLABS:
            entry[slab] = {k: float(np.nanmean([float(s[slab][k]) if s[slab].get(k) is not None else np.nan for s in per_seed])) for k in KEYS}
        entry["white_linear"] = float(np.mean([s["white"] for s in per_seed]))
        entry["seconds"] = round(time.time() - start, 1)
        entry["peak_rss_mb"] = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 1)
        results[label] = entry
        result_path.write_text(json.dumps(results, indent=1, default=float) + "\n")
        sup, both = entry["superficial"], entry["all"]
        print(f"{label}: ridges/V {sup['ridge_brightness_rel']:.3f} (p10 {sup['ridge_brightness_p10_rel']:.3f}, p90 {sup['ridge_brightness_p90_rel']:.3f}), beading {sup['ridge_beading_cv']:.3f} r1 {sup['ridge_beading_r1']:.2f}, wide grain {sup['wide_grain_cv']:.3f} r1 {sup['wide_grain_r1']:.2f}, median/V {sup['grey_p50_rel']:.3f}, density {sup['density']:.3f}, skeleton {sup['skeleton_mm_per_mm2']:.1f}, gap {sup['ridge_gap_rel']:.3f}, wide fwhm {sup['wide_fwhm_um']:.1f}, edge {sup['wide_edge_10_90_um']:.1f}, ridge fwhm {sup['ridge_fwhm_um']:.1f} | deep: ridges {entry['deep']['ridge_brightness_rel']:.3f}, median/V {entry['deep']['grey_p50_rel']:.3f}, density {entry['deep']['density']:.3f}, skeleton {entry['deep']['skeleton_mm_per_mm2']:.1f}, p99 {entry['deep']['grey_p99']:.0f}, gap {entry['deep']['ridge_gap_rel']:.3f}, zone area {entry['deep']['zone_area_mm2']:.2f} | all: ridges {both['ridge_brightness_rel']:.3f}, median/V {both['grey_p50_rel']:.3f}, density {both['density']:.3f} | black share sup {entry['superficial'].get('grey_black_share', float('nan')):.3f} | white {entry['white_linear']:.3f} | {entry['seconds']} s, {entry['peak_rss_mb']} MB", flush=True)


if __name__ == "__main__":
    main()
