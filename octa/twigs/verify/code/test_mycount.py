"""Synthetic pictures whose answer is known, for my counter (mycount.py). My own generator, not the
colleague's synth.py: a Voronoi bed of thin lines round a dark zone, vessels laid over it as blurred
flat-topped lines, multiplicative speckle and a noise floor.

    run.sh verify/code/test_mycount.py  -> verify/work/test_mycount.json and printed lines; exit code = failures
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import Voronoi
from scipy.special import erf

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mycount as M

UM = 9.375
PIX = 320
SIGMA_UM = 7.5  # blur of the picture (FWHM 17.7 um): a thin line then looks about 19 um wide


def blurred_box(d_um: np.ndarray, width_um: float) -> np.ndarray:
    s = np.sqrt(2.0) * SIGMA_UM
    return 0.5 * (erf((width_um / 2 - d_um) / s) + erf((width_um / 2 + d_um) / s))


def draw(canvas: np.ndarray, pts_um: np.ndarray, width_um: float, amplitude: float, normalise: bool) -> None:
    """Maximum of the canvas and a line (polyline in um, x to the right, y down) with a blurred box profile."""
    peak = float(blurred_box(np.zeros(1), width_um)[0]) if normalise else 1.0
    reach = width_um / 2 + 3.5 * SIGMA_UM
    for (x0, y0), (x1, y1) in zip(pts_um[:-1], pts_um[1:]):
        c0, c1 = int(np.floor((min(x0, x1) - reach) / UM)), int(np.ceil((max(x0, x1) + reach) / UM)) + 1
        r0, r1 = int(np.floor((min(y0, y1) - reach) / UM)), int(np.ceil((max(y0, y1) + reach) / UM)) + 1
        c0, c1, r0, r1 = max(c0, 0), min(c1, PIX), max(r0, 0), min(r1, PIX)
        if c1 <= c0 or r1 <= r0:
            continue
        px = (np.arange(c0, c1) + 0.5) * UM - x0
        py = ((np.arange(r0, r1) + 0.5) * UM - y0)[:, None]
        dx, dy = x1 - x0, y1 - y0
        l2 = max(dx * dx + dy * dy, 1e-9)
        t = np.clip((px * dx + py * dy) / l2, 0.0, 1.0)
        d = np.hypot(px - t * dx, py - t * dy)
        sub = canvas[r0:r1, c0:c1]
        np.maximum(sub, amplitude * blurred_box(d, width_um) / peak, out=sub)


def bed(rng: np.random.Generator, centre_um: tuple[float, float], zone_um: float, mean: float = 0.42, spread: float = 0.2) -> np.ndarray:
    side = PIX * UM
    pitch = 85.0
    xs, ys = np.meshgrid(np.arange(-2 * pitch, side + 2 * pitch, pitch), np.arange(-2 * pitch, side + 2 * pitch, pitch * 0.866))
    xs = xs + (np.arange(xs.shape[0]) % 2)[:, None] * pitch / 2
    pts = np.c_[xs.ravel(), ys.ravel()] + rng.normal(0, 0.28 * pitch, (xs.size, 2))
    pts = pts[np.hypot(pts[:, 0] - centre_um[0], pts[:, 1] - centre_um[1]) > zone_um * 0.6]
    vor = Voronoi(pts)
    canvas = np.zeros((PIX, PIX))
    for a, b in vor.ridge_vertices:
        if a < 0 or b < 0:
            continue
        p, q = vor.vertices[a], vor.vertices[b]
        if min(np.hypot(*(p - centre_um)), np.hypot(*(q - centre_um))) < zone_um:
            continue
        mid = 0.5 * (p + q) + rng.normal(0, 4.0, 2)
        draw(canvas, np.array([p, mid, q]), 7.0, mean * np.exp(rng.normal(0, spread)), True)
    return canvas


def vessel_path(angle: float, centre_um: tuple[float, float], r0: float, r1: float, tilt_deg: float = 0.0, wave_um: float = 0.0, wavelength_um: float = 300.0, phase: float = 0.0) -> np.ndarray:
    s = np.arange(0.0, r1 - r0 + 1.0, 5.0)
    heading = angle + np.deg2rad(tilt_deg)
    start = np.array(centre_um) + r0 * np.array([np.cos(angle), np.sin(angle)])
    along, across = np.array([np.cos(heading), np.sin(heading)]), np.array([-np.sin(heading), np.cos(heading)])
    return start + s[:, None] * along + (wave_um * np.sqrt(2.0) * np.sin(2 * np.pi * s / wavelength_um + phase))[:, None] * across


def finish(canvas: np.ndarray, rng: np.random.Generator, cv: float = 0.25) -> np.ndarray:
    sd = np.sqrt(np.log(1 + cv * cv))
    field = ndi.gaussian_filter(rng.normal(0, 1, canvas.shape), 0.6)
    field /= field.std()
    speckle = np.exp(sd * field - 0.5 * sd * sd)
    floor = np.abs(ndi.gaussian_filter(rng.normal(0.0, 1.0, canvas.shape), 0.6)) * 0.10
    return np.clip(235.0 * np.maximum(canvas * speckle, floor), 0, 255)


def nearest(result: dict, radius: float, point_rc: tuple[float, float], within_um: float = 30.0):
    best, hit = within_um, None
    for c in result["crossings"]:
        if c["radius_mm"] == radius:
            d = np.hypot(c["row"] - point_rc[0], c["col"] - point_rc[1]) * UM
            if d < best:
                best, hit = d, c
    return hit


def main() -> int:
    out, failures = {}, 0

    def check(name: str, ok: bool, text: str) -> None:
        nonlocal failures
        failures += not ok
        print(("pass  " if ok else "FAIL  ") + name + ": " + text, flush=True)

    side = PIX * UM
    # A. the centre of the zone
    errors = []
    for k, off in enumerate(((0, 0), (150, -100), (-200, 250), (300, 300))):
        rng = np.random.default_rng(100 + k)
        centre = (side / 2 + off[0], side / 2 + off[1])
        img = finish(bed(rng, centre, 280.0), rng)
        res = M.measure(img, UM)
        errors.append(float(np.hypot(res["picture"]["zone_col"] * UM + UM / 2 - centre[0], res["picture"]["zone_row"] * UM + UM / 2 - centre[1])))
    out["A_centre_error_um"] = errors
    check("A centre", max(errors) < 40.0, f"four zones up to 420 um off the middle found {min(errors):.0f} to {max(errors):.0f} um off")

    # B. eight vessels of 26 to 45 um and 0.8 to 1.0 V on a bed; C. the bed alone
    table = {f"{t:.2f}": [] for t in M.THRESHOLDS}
    alone = {f"{t:.2f}": [] for t in M.THRESHOLDS}
    widths_true, widths_read, bright_true, bright_read, found_at = [], [], [], [], []
    for k in range(6):
        rng = np.random.default_rng(200 + k)
        centre = (side / 2 + rng.uniform(-80, 80), side / 2 + rng.uniform(-80, 80))
        base = bed(rng, centre, 280.0)
        img0 = finish(base.copy(), np.random.default_rng(900 + k))
        res0 = M.measure(img0, UM, v=235.0)  # a bed alone has no plateau to find: the known one is given
        for r, row in M.counts(res0).items():
            for t in alone:
                alone[t].append(row[t])
        canvas = base.copy()
        specs = []
        for j in range(8):
            angle = 2 * np.pi * (j + rng.uniform(-0.2, 0.2)) / 8
            width, amp = rng.uniform(26, 45), rng.uniform(0.8, 1.0)
            path = vessel_path(angle, centre, 350.0, 2400.0, tilt_deg=rng.uniform(-15, 15), wave_um=rng.uniform(0, 5), phase=rng.uniform(0, 6.28))
            draw(canvas, path, width, amp, False)
            specs.append((path, width, amp))
        img = finish(canvas, np.random.default_rng(900 + k))
        res = M.measure(img, UM, centre=(centre[1] / UM - 0.5, centre[0] / UM - 0.5))
        got = M.counts(res)
        for r in M.RADII_MM:
            share = res["picture"]["share_of_circle"][f"{r:.2f}"]
            if share < 0.999:
                continue
            for t in table:
                table[t].append(got[f"{r:.2f}"][t])
            for path, width, amp in specs:
                rad = np.hypot(path[:, 0] - centre[0], path[:, 1] - centre[1])
                i = int(np.argmin(np.abs(rad - 1000.0 * r)))
                hit = nearest(res, r, (path[i, 1] / UM - 0.5, path[i, 0] / UM - 0.5))
                found_at.append(hit is not None)
                if hit is not None and np.isfinite(hit["width_um"]):
                    widths_true.append(width), widths_read.append(hit["width_um"]), bright_true.append(amp), bright_read.append(hit["persistence"])
    counts_mean = {t: float(np.mean(v)) for t, v in table.items()}
    alone_mean = {t: float(np.mean(v)) for t, v in alone.items()}
    out["B_count_of_8"] = counts_mean
    out["C_bed_alone"] = alone_mean
    werr = np.array(widths_read) - np.array(widths_true)
    berr = np.array(bright_read) - np.array(bright_true)
    out["B_width_error_um"] = [float(werr.mean()), float(werr.std())]
    out["B_brightness_error_V"] = [float(berr.mean()), float(berr.std())]
    check("B count", abs(counts_mean["0.60"] - 8.0) < 1.0 and abs(counts_mean["0.65"] - 8.0) < 1.0, "8 vessels of 0.8 to 1.0 V per circle; counted at T = 0.45 ... 0.80: " + ", ".join(f"{counts_mean[t]:.2f}" for t in counts_mean) + f"; found at its place {np.mean(found_at):.3f}")
    check("C bed alone", alone_mean["0.65"] < 1.5, "a bed alone (ridges 0.42 V, spread 0.2 in the logarithm); counted at T = 0.45 ... 0.80: " + ", ".join(f"{alone_mean[t]:.2f}" for t in alone_mean))
    check("B width, brightness", abs(werr.mean()) < 4.0 and abs(berr.mean()) < 0.12, f"width read minus true {werr.mean():+.1f} +- {werr.std():.1f} um; persistence minus amplitude {berr.mean():+.3f} +- {berr.std():.3f} V")

    # D. thin lines (as wide as a capillary) of known brightness on the bed: which share is counted at each T
    thin = {}
    for amp in (0.50, 0.60, 0.70, 0.80, 0.90):
        hits = {f"{t:.2f}": [] for t in M.THRESHOLDS}
        for k in range(3):
            rng = np.random.default_rng(300 + k)
            centre = (side / 2, side / 2)
            canvas = bed(rng, centre, 280.0)
            paths = []
            for j in range(10):
                angle = 2 * np.pi * (j + 0.3) / 10
                path = vessel_path(angle, centre, 350.0, 2400.0)
                draw(canvas, path, 12.0, amp, True)
                paths.append(path)
            img = finish(canvas, np.random.default_rng(700 + k))
            res = M.measure(img, UM, centre=(centre[1] / UM - 0.5, centre[0] / UM - 0.5), v=235.0)
            for r in (0.6, 0.8, 1.0, 1.2):
                for path in paths:
                    rad = np.hypot(path[:, 0] - centre[0], path[:, 1] - centre[1])
                    i = int(np.argmin(np.abs(rad - 1000.0 * r)))
                    hit = nearest(res, r, (path[i, 1] / UM - 0.5, path[i, 0] / UM - 0.5))
                    for t in hits:
                        hits[t].append(bool(hit is not None and hit["persistence"] >= float(t)))
        thin[f"{amp:.2f}"] = {t: float(np.mean(v)) for t, v in hits.items()}
    out["D_thin_lines"] = thin
    for amp, row in thin.items():
        print(f"      D thin line of {amp} V: share counted at T = 0.45 ... 0.80: " + ", ".join(f"{row[t]:.2f}" for t in row))
    check("D thin lines", thin["0.90"]["0.50"] > 0.8 and thin["0.60"]["0.50"] < 0.1 and thin["0.90"]["0.65"] < 0.1, "a line as thin as a capillary reads about 0.6 of its brightness (the smoothing): at T = 0.50 one of 0.9 V is counted and one of 0.6 V is not; from T = 0.60 no thin line is counted, however bright")

    # E. straightness and direction: straight lines and waves of known size
    rows = []
    for wave in (0.0, 4.0, 8.0, 12.0):
        loc, rms, ang = [], [], []
        for k in range(3):
            rng = np.random.default_rng(400 + k)
            centre = (side / 2, side / 2)
            canvas = bed(rng, centre, 280.0)
            paths = []
            for j in range(8):
                path = vessel_path(2 * np.pi * (j + 0.4) / 8, centre, 350.0, 2400.0, wave_um=wave, wavelength_um=250.0, phase=rng.uniform(0, 6.28))
                draw(canvas, path, 30.0, 0.9, False)
                paths.append(path)
            img = finish(canvas, np.random.default_rng(600 + k))
            res = M.measure(img, UM, centre=(centre[1] / UM - 0.5, centre[0] / UM - 0.5))
            for r in (0.6, 0.8, 1.0, 1.2):
                for path in paths:
                    rad = np.hypot(path[:, 0] - centre[0], path[:, 1] - centre[1])
                    i = int(np.argmin(np.abs(rad - 1000.0 * r)))
                    hit = nearest(res, r, (path[i, 1] / UM - 0.5, path[i, 0] / UM - 0.5))
                    if hit is not None and np.isfinite(hit["rms_um"]):
                        loc.append(hit["length_over_chord"]), rms.append(hit["rms_um"]), ang.append(hit["angle_to_radius_deg"])
        rows.append({"wave_rms_um": wave, "length_over_chord": float(np.median(loc)), "rms_um": float(np.median(rms)), "share_straight": float(np.mean(np.array(rms) <= M.STRAIGHT_RMS_UM)), "angle_deg": float(np.median(ang)), "n": len(loc)})
        print(f"      E radial vessel of 30 um with a wave of {wave:.0f} um rms at 250 um: length over chord {rows[-1]['length_over_chord']:.3f}, rms from a line {rows[-1]['rms_um']:.1f} um, straight {rows[-1]['share_straight']:.2f}, angle to the radius {rows[-1]['angle_deg']:.1f} deg (n {len(loc)})")
    out["E_straightness"] = rows
    check("E straightness", rows[0]["rms_um"] < rows[2]["rms_um"] and rows[0]["share_straight"] > rows[3]["share_straight"] and rows[0]["angle_deg"] < 8.0, "a straight radial vessel reads straighter than a waved one and lies along the radius")
    (Path(__file__).resolve().parent.parent / "work" / "test_mycount.json").write_text(json.dumps(out, indent=1) + "\n")
    return failures


if __name__ == "__main__":
    sys.exit(main())
