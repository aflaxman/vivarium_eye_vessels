"""The core chain of the instrument specification as experiment E6 ran it, with the device as an
argument instead of a setting of the process.

A copy of the functions of `design/judging_instrument/spec_work/scripts/e6_slab_rule_display.py`
(occupancy of 5 um depth cells on a fine grid, beam of 8.6 um with its travel during an A-scan, the
overlap law in the plane with B = 0.32, log-normal speckle per cell and A-scan, exponential noise per
cell, maximum over the cells of a slab, mean of the volumes, smoothing, display). Nothing of the
arithmetic is changed; `check_against_e6` renders one network of E6 again and compares the picture
pixel by pixel with the file that E6 wrote.

Presets (the settings E6 ended with, LOG 06:48):
  angiovue_3mm  304 px, two volumes, slabs -10..102 and 102..190 um (bed-coded depths), smoothing
                0.5 px, 99th percentile of the superficial picture at grey 209, deep gain 1.25
  triton_3mm    320 px, one volume, the cut of AngioVue, smoothing 0.55 px, ceiling at grey 240
                reached by the 96th percentile, deep gain 1.25, JPEG quality 75
  plex_3mm      300 px, one volume, the Zeiss rule (-10..140 and 140..200 um), smoothing 0.58 px,
                local background 0.35 x Gaussian of 6 px taken off, 99th percentile at grey 215
Every preset: beam 8.6 um, B 0.32, speckle CV 0.45 per cell (independent in depth, 0.15 along the
fast axis), noise 0.0084 per cell. `flow=False` is "every capillary" (saturated response).
"""
from __future__ import annotations

import io
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image
from scipy import ndimage as ndi
from scipy.signal import lfilter

OCTA = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(OCTA / "design" / "judging_instrument" / "measure_code"))
import render_lib as rl  # noqa: E402  (bed_coded and the cached copies of the round 1 networks; read only)

PRESETS = {
    "angiovue_3mm": {"pixels": 304, "volumes": 2, "slabs": {"superficial": (-10.0, 102.0), "deep": (102.0, 190.0), "all": (-10.0, 190.0)}, "tau_ms": 5.0, "smooth_px": 0.5, "p99_grey": 209.0, "jpeg": None, "ceiling_at": 0.0, "deep_gain": 1.25, "local": None},
    "triton_3mm": {"pixels": 320, "volumes": 1, "slabs": {"superficial": (-10.0, 102.0), "deep": (102.0, 190.0), "all": (-10.0, 190.0)}, "tau_ms": 3.7, "smooth_px": 0.55, "p99_grey": 239.0, "jpeg": 75, "ceiling_at": 96.0, "deep_gain": 1.25, "local": None},
    "plex_3mm": {"pixels": 300, "volumes": 1, "slabs": {"superficial": (-10.0, 140.0), "deep": (140.0, 200.0), "all": (-10.0, 200.0)}, "tau_ms": 3.5, "smooth_px": 0.58, "p99_grey": 215.0, "jpeg": None, "ceiling_at": 0.0, "deep_gain": 1.0, "local": (0.35, 6.0)},
}
FIELD_MM = 3.0
FINE = 4
MARGIN = 8 * FINE
BEAM_FWHM_UM = 8.6
SCAN_DUTY = 0.85
OVERLAP_B = 0.32
Z0_UM, DZ_UM, CELLS = -10.0, 5.0, 42
NOISE_SCALE = 0.0084
ALPHA_PER_MS, V_REF = 2.0, 1.3
BEAD_LUMEN_UM = 10.0
CELL_FREE_UM = 0.9
SPECKLE_CV = 0.45
SPECKLE_RHO = 0.15

ROUND2 = OCTA / "round2"
NETWORKS = {f"lobules_{seed}_3": ROUND2 / "lobules" / "networks" / f"{seed}_fovea3mm" for seed in range(6001, 6009)}
NETWORKS.update({f"sprouts_{seed}_3": ROUND2 / "sprouts" / "networks" / f"eye{seed}_3mm_fovea" for seed in range(6001, 6009)})
JUDGE_NETS = ("units_2001_3", "units_57_3", "mesh_2001_3")  # bed-coded copies that the judge cached (round 1)


def network(name: str, cache: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Bed-coded tables of a network (the copy that E6 renders): the judge's cache for the round 1
    networks, my own cache (made with the judge's `bed_coded`) for the round 2 networks."""
    if name in JUDGE_NETS:
        nodes, segments, _ = rl.network(name)
        return nodes.reset_index(drop=True), segments
    prefix = cache / name
    if not Path(f"{prefix}_segments.parquet").exists():
        cache.mkdir(parents=True, exist_ok=True)
        nodes = pd.read_parquet(f"{NETWORKS[name]}_nodes.parquet")
        segments = pd.read_parquet(f"{NETWORKS[name]}_segments.parquet")
        new_nodes, new_segments, stats = rl.bed_coded(nodes, segments)
        new_nodes.to_parquet(f"{prefix}_nodes.parquet")
        new_segments.to_parquet(f"{prefix}_segments.parquet")
        Path(f"{prefix}.json").write_text(json.dumps({"source": str(NETWORKS[name]), "bed_coding": stats}, indent=1, default=float) + "\n")
    return pd.read_parquet(f"{prefix}_nodes.parquet").reset_index(drop=True), pd.read_parquet(f"{prefix}_segments.parquet")


def occupancy(nodes, segments, pixels: int, flow: bool, tau_ms: float):
    f_um = 1000.0 * FIELD_MM / pixels / FINE
    n = pixels * FINE + 2 * MARGIN
    cover = np.zeros((CELLS, n, n), dtype=np.uint8)
    moving = np.zeros((CELLS, n, n), dtype=np.uint8) if flow else None
    a, b = segments["a"].to_numpy(), segments["b"].to_numpy()
    x, y, z = (nodes[c].to_numpy(float) for c in ("x", "y", "depth"))
    half = FIELD_MM / 2.0
    ax, bx = (x[a] + half) * 1000.0 / f_um + MARGIN, (x[b] + half) * 1000.0 / f_um + MARGIN
    ay, by = (half - y[a]) * 1000.0 / f_um + MARGIN, (half - y[b]) * 1000.0 / f_um + MARGIN
    az, bz = z[a] * 1000.0, z[b] * 1000.0
    radius_um = segments["radius"].to_numpy(float) * 1000.0
    weight = np.ones(len(a))
    if flow:
        speed = segments["speed"].to_numpy(float)
        full = segments["radius"].to_numpy(float) * 1000.0
        red = np.abs(speed) * (full / np.maximum(full - CELL_FREE_UM, 0.5)) ** 2
        weight = np.where(np.isfinite(speed), 1.0 - np.exp(-ALPHA_PER_MS * tau_ms * red / V_REF), 1.0)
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
        drawn += 1
    return cover, moving, drawn


def _sample(fine: np.ndarray) -> np.ndarray:
    c = fine[MARGIN:-MARGIN, MARGIN:-MARGIN]
    return 0.25 * (c[1::FINE, 1::FINE] + c[2::FINE, 1::FINE] + c[1::FINE, 2::FINE] + c[2::FINE, 2::FINE])


def signals(cover: np.ndarray, moving: np.ndarray | None, pixels: int, volumes: int) -> list[np.ndarray]:
    """Noise-free signal of every cell at the A-scans, for the x-fast (and the y-fast) volume."""
    f_um = 1000.0 * FIELD_MM / pixels / FINE
    sigma = BEAM_FWHM_UM / 2.3548 / f_um
    sweep = SCAN_DUTY * FINE
    fast = float(np.hypot(sigma, sweep / np.sqrt(12.0)))
    out = []
    for fast_axis in (1, 0)[:volumes]:
        s = np.zeros((CELLS, pixels, pixels), dtype=np.float32)
        sig = (sigma, fast) if fast_axis == 1 else (fast, sigma)
        for k in range(CELLS):
            if not cover[k].any():
                continue
            o = ndi.gaussian_filter(cover[k].astype(np.float32) / 255.0, sig, mode="constant")
            og = o if moving is None else ndi.gaussian_filter(moving[k].astype(np.float32) / 255.0, sig, mode="constant")
            s[k] = _sample(og / (OVERLAP_B * (1.0 - o) + o + 1e-12))
        out.append(s)
    return out


def acquire(sig: list, slabs_um: dict, seed: int, cv: float = SPECKLE_CV, rho: float = SPECKLE_RHO) -> dict[str, np.ndarray]:
    """Speckle and noise per cell, maximum over the cells of each slab, mean of the volumes."""
    centre = Z0_UM + DZ_UM * (np.arange(CELLS) + 0.5)
    pixels = sig[0].shape[1]
    slabs = {name: np.zeros((pixels, pixels), dtype=np.float64) for name in slabs_um}
    for volume, s in enumerate(sig):
        rng = np.random.default_rng([seed, volume])
        fast_axis = 2 if volume == 0 else 1
        if cv > 0:
            zf = rng.standard_normal(s.shape).astype(np.float32)
            if rho > 0:
                zf = lfilter([np.sqrt(1.0 - rho * rho)], [1.0, -rho], zf, axis=fast_axis).astype(np.float32)
                zf /= zf.std()
            # E6 multiplies by a share array that is 1 wherever its beading term is off; the variance is then this
            variance = np.log(1.0 + cv * cv) + np.zeros(s.shape, dtype=np.float32) * np.log(1.0)
            sd = np.sqrt(variance)
            value = s * np.exp(sd * zf - 0.5 * variance)
        else:
            value = s.copy()
        value = np.maximum(value, NOISE_SCALE * rng.exponential(size=s.shape).astype(np.float32))
        for name, (top, bottom) in slabs_um.items():
            pick = (centre >= top) & (centre < bottom)
            slabs[name] += value[pick].max(axis=0) / len(sig)
    return slabs


def display(slabs: dict[str, np.ndarray], preset: dict) -> tuple[dict[str, np.ndarray], float]:
    smooth = {name: ndi.gaussian_filter(v, preset["smooth_px"], mode="nearest") for name, v in slabs.items()}
    if "deep" in smooth:
        smooth["deep"] = smooth["deep"] * preset["deep_gain"]
    if preset["local"]:
        amount, sigma_px = preset["local"]
        smooth = {name: np.maximum(v - amount * ndi.gaussian_filter(v, sigma_px, mode="nearest"), 0.0) for name, v in smooth.items()}
    if preset["ceiling_at"] > 0:
        white = float(np.percentile(smooth["superficial"], preset["ceiling_at"])) * 255.0 / preset["p99_grey"]
        out = {name: np.clip(np.round(255.0 * v / white), 0, preset["p99_grey"] + 1).astype(np.uint8) for name, v in smooth.items()}
    else:
        white = float(np.percentile(smooth["superficial"], 99.0)) * 255.0 / preset["p99_grey"]
        out = {name: np.clip(np.round(255.0 * v / white), 0, 255).astype(np.uint8) for name, v in smooth.items()}
    if preset["jpeg"]:
        for name, img in out.items():
            buffer = io.BytesIO()
            Image.fromarray(img).convert("RGB").save(buffer, "JPEG", quality=preset["jpeg"])
            buffer.seek(0)
            out[name] = np.asarray(Image.open(buffer).convert("L"))
    return out, white


def build(nodes, segments, device: str, flow: bool = False) -> list:
    preset = PRESETS[device]
    cover, moving, _ = occupancy(nodes, segments, preset["pixels"], flow, preset["tau_ms"])
    return signals(cover, moving, preset["pixels"], preset["volumes"])


def render(sig: list, device: str, seed: int) -> tuple[dict[str, np.ndarray], dict[str, np.ndarray], float]:
    """Pictures (uint8) of the slabs of one acquisition, the slabs before the display (linear, plateau
    of a wide vessel near 1 before speckle) and the white level of the display in those units."""
    preset = PRESETS[device]
    linear = acquire(sig, preset["slabs"], seed)
    pictures, white = display(linear, preset)
    return pictures, linear, white


def check_against_e6(cache: Path) -> dict:
    """Render what E6 rendered (Triton, every capillary, mesh 2001, seed 1; and with the flow response,
    units 2001) and compare with E6's files."""
    e6 = OCTA / "design" / "judging_instrument" / "spec_work" / "e6"
    out = {}
    for net, label, flow in (("mesh_2001_3", "c45", False), ("units_2001_3", "c45_flow", True)):
        nodes, segments = network(net, cache)
        sig = build(nodes, segments, "triton_3mm", flow=flow)
        pictures, _, _ = render(sig, "triton_3mm", 1)
        for slab in ("superficial", "deep"):
            theirs = np.asarray(Image.open(e6 / f"triton_3mm_2beds_B0.32_ceil96_gain1.25_localnone_black0__{net}__{label}__s1__{slab}.png").convert("L"))
            mine = pictures[slab]
            out[f"{net}/{label}/{slab}"] = {"pixels_that_differ": int((mine != theirs).sum()), "largest_difference": int(np.abs(mine.astype(int) - theirs.astype(int)).max())}
    nodes, segments = network("units_2001_3", cache)
    sig = build(nodes, segments, "plex_3mm", flow=True)
    pictures, _, _ = render(sig, "plex_3mm", 1)
    for slab in ("superficial", "deep"):
        theirs = np.asarray(Image.open(e6 / f"plex_3mm_B0.32_ceil0_gain1_local0.35-6_black0__units_2001_3__c45_flow__s1__{slab}.png").convert("L"))
        out[f"plex/units_2001_3/c45_flow/{slab}"] = {"pixels_that_differ": int((pictures[slab] != theirs).sum()), "largest_difference": int(np.abs(pictures[slab].astype(int) - theirs.astype(int)).max())}
    return out


if __name__ == "__main__":
    result = check_against_e6(Path(sys.argv[1]))
    print(json.dumps(result, indent=1))
