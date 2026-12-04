"""Tests of spokes.py on synthetic pictures whose answer is known (synth.py).

    run.sh code/test_spokes.py            exit code = number of failures; numbers in work/test_spokes.json

Each test states what is known, what was measured and the tolerance. The tolerances are what the
counter is good for; they are quoted in the report beside every number that rests on it.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

import spokes
import synth

UM = 9.375
OUT = Path(__file__).resolve().parent.parent / "work" / "test_spokes.json"
results: dict = {}
failures: list[str] = []


def check(name: str, ok: bool, detail: str) -> None:
    print(("ok   " if ok else "FAIL ") + name + ": " + detail, flush=True)
    results[name] = {"ok": bool(ok), "detail": detail}
    if not ok:
        failures.append(name)


def rc(centre_um: tuple[float, float]) -> tuple[float, float]:
    return (centre_um[1] / UM - 0.5, centre_um[0] / UM - 0.5)


def truth_section(clean: np.ndarray, point_um: np.ndarray, normal: np.ndarray) -> dict:
    """The cross-section rule applied to the noise-free picture along the exact normal of a vessel."""
    offsets = np.arange(-spokes.REACH_UM / UM - 2.0, spokes.REACH_UM / UM + 2.0 + 1e-6, 0.25)
    r0, c0 = point_um[1] / UM - 0.5, point_um[0] / UM - 0.5
    profile = spokes._sample(clean * 200.0, r0 + offsets * normal[1], c0 + offsets * normal[0])
    return spokes.cross_section(profile, offsets * UM)


def near(c: dict, angle: float, radius: float | None = None, tol: float = 2.5) -> bool:
    return abs((c["theta_deg"] - angle + 180.0) % 360.0 - 180.0) < tol and (radius is None or abs(c["radius_mm"] - radius) < 1e-6)


# --------------------------------------------------------------------------- A: the centre
errors = []
for k, (dx, dy, hole) in enumerate([(150.0, -100.0, 280.0), (-320.0, 240.0, 220.0), (40.0, 380.0, 330.0), (0.0, 0.0, 180.0)]):
    centre = (1500.0 + dx, 1500.0 + dy)
    cv = synth.Canvas(320, UM)
    cv.bed(seed=20 + k, spacing_um=70.0, hole=(centre[0], centre[1], hole))
    res = spokes.measure(cv.picture(seed=k), UM, radii_mm=(0.6,))
    p = res["picture"]
    errors.append(UM * np.hypot(p["centre_row"] - rc(centre)[0], p["centre_col"] - rc(centre)[1]))
check("A centre of the zone", max(errors) <= 25.0, f"four zones (radius 180 to 330 um, up to 400 um off the middle): distance of the found centre from the true one {', '.join(f'{e:.0f}' for e in errors)} um (tolerance 25)")

# --------------------------------------------------------------------------- B: width and brightness
vessels = [(10, 30, 1.0), (55, 40, 1.0), (100, 50, 1.0), (145, 60, 1.0), (190, 20, 0.8), (235, 20, 0.8), (280, 25, 0.9), (325, 12, 0.65)]
centre = (1650.0, 1400.0)
for bed in (False, True):
    rows: dict = {}
    truth: dict = {}
    for seed in (1, 2, 3):
        cv = synth.Canvas(320, UM)
        if bed:
            cv.bed(seed=seed, spacing_um=70.0, spread=0.25, hole=(centre[0], centre[1], 280.0))
        else:
            th = np.linspace(0, 2 * np.pi, 200)
            cv.tube(np.stack([centre[0] + 290 * np.cos(th), centre[1] + 290 * np.sin(th)], axis=1), 6.5, 0.5)
        for ang, lumen, reads in vessels:
            cv.tube(synth.radial_line(centre, ang, 320.0, 1400.0), lumen, reads)
        clean = cv.clean()
        res = spokes.measure(cv.picture(seed=seed + 10), UM, centre=rc(centre))
        for ang, lumen, reads in vessels:
            a = np.radians(ang)
            if not bed and seed == 1:
                truth[(lumen, reads)] = truth_section(clean, np.array(centre) + 800.0 * np.array([np.cos(a), np.sin(a)]), np.array([-np.sin(a), np.cos(a)]))
            for c in res["crossings"]:
                if c["radius_mm"] >= 0.44 and near(c, ang):
                    rows.setdefault((lumen, reads), []).append((c["width_um"], c["brightness"]))
    if not bed:
        alone = truth
    worst_w, worst_b, lines = 0.0, 0.0, []
    for key in sorted(rows):
        w = np.array(rows[key])
        t = alone[key]
        dw, db = w[:, 0].mean() - t["width_um"], w[:, 1].mean() - t["top"] / 200.0
        if key[0] >= 20:
            worst_w, worst_b = max(worst_w, abs(dw)), max(worst_b, abs(db))
        lines.append(f"lumen {key[0]} um reading {key[1]:.2f}: width {w[:,0].mean():.1f} +- {w[:,0].std():.1f} (noise-free alone {t['width_um']:.1f}), brightness {w[:,1].mean():.2f} ({t['top']/200.0:.2f})")
    results[f"B detail bed={bed}"] = lines
    tol_w = 3.0 if not bed else 5.0
    check(f"B width and brightness, {'on a bed' if bed else 'no bed'}", worst_w <= tol_w and worst_b <= 0.08, f"largest error of the mean width {worst_w:.1f} um (tolerance {tol_w:.0f}), of the brightness {worst_b:.2f} V (0.08), lumens 20 to 60 um, {sum(len(v) for v in rows.values())} crossings; " + "; ".join(lines))

# --------------------------------------------------------------------------- C: the count; D: false alarms
six = [(15, 30, 1.0), (75, 45, 1.0), (135, 26, 0.95), (195, 60, 1.0), (255, 35, 1.0), (315, 28, 0.95)]
found_counts, false_counts, thin_false = [], [], []
for seed in range(1, 7):
    centre = (1500.0 + 60.0 * np.cos(seed), 1500.0 + 60.0 * np.sin(seed))
    for with_vessels in (True, False):
        cv = synth.Canvas(320, UM)
        cv.bed(seed=100 + seed, spacing_um=70.0, spread=0.25, hole=(centre[0], centre[1], 270.0))
        cv.tube(np.array([[40.0, 45.0], [2960.0, 45.0]]), 50.0, 1.0)  # a wide vessel outside every circle: the plateau
        if with_vessels:
            for ang, lumen, reads in six:
                cv.tube(synth.radial_line(centre, ang + 7 * seed, 300.0, 1420.0), lumen, reads)
        res = spokes.measure(cv.picture(seed=seed), UM)
        for radius, circle in res["circles"].items():
            if radius < 0.44:
                continue
            if with_vessels:
                hit = sum(any(c["stands_out"] and near(c, ang + 7 * seed, radius, 3.0) for c in res["crossings"]) for ang, _, _ in six)
                extra = sum(c["stands_out"] and c["radius_mm"] == radius and not any(near(c, ang + 7 * seed, None, 3.0) for ang, _, _ in six) for c in res["crossings"])
                found_counts.append((radius, hit, extra, circle["stand_out"]))
            else:
                false_counts.append((radius, circle["stand_out"]))
fc = np.array(found_counts)
check("C six vessels on a bed", fc[:, 1].mean() >= 5.6 and fc[:, 2].mean() <= 1.0, f"six wide vessels (26 to 60 um) cross five circles in six pictures: found {fc[:,1].mean():.2f} of 6 per circle (least {fc[:,1].min():.0f}); besides them {fc[:,2].mean():.2f} per circle stand out (most {fc[:,2].max():.0f}); count given per circle {fc[:,3].mean():.2f}")
results["C by radius"] = {f"{r:.2f}": {"found": float(fc[fc[:, 0] == r, 1].mean()), "extra": float(fc[fc[:, 0] == r, 2].mean())} for r in sorted(set(fc[:, 0]))}
fa = np.array(false_counts)
check("D bed alone", fa[:, 1].mean() <= 1.5, f"a bed without any vessel, six pictures: {fa[:,1].mean():.2f} crossings per circle stand out (most {fa[:,1].max():.0f}); by radius " + ", ".join(f"{r:.2f}: {fa[fa[:,0]==r,1].mean():.2f}" for r in sorted(set(fa[:, 0]))))

# --------------------------------------------------------------------------- E: the angle to the radius
centre = (1500.0, 1500.0)
tilts = [0.0, 20.0, 45.0, 70.0, 90.0, 10.0, 30.0, 60.0]
errs = []
for seed in (1, 2, 3):
    cv = synth.Canvas(320, UM)
    cv.bed(seed=200 + seed, spacing_um=70.0, spread=0.25, hole=(centre[0], centre[1], 270.0))
    for k, tilt in enumerate(tilts):
        cv.tube(synth.radial_line(centre, 45.0 * k + 5.0, 0.0, 500.0, tilt_deg=tilt, at_um=800.0), 32.0, 1.0)
    res = spokes.measure(cv.picture(seed=seed), UM, centre=rc(centre), radii_mm=(0.8,))
    for k, tilt in enumerate(tilts):
        got = sorted((abs((c["theta_deg"] - 45.0 * k - 5.0 + 180.0) % 360.0 - 180.0), c["angle_deg"]) for c in res["crossings"] if c["stands_out"] and near(c, 45.0 * k + 5.0, 0.8, 4.0 + 10.0 * np.sin(np.radians(tilt))))
        errs.append((tilt, got[0][1] - tilt if got else np.nan))
errs = np.array(errs)
by_tilt = "; ".join(f"{t:.0f}: {np.nanmean(errs[errs[:,0]==t,1]):+.1f}" for t in sorted(set(errs[:, 0])))
check("E angle to the radius", np.isfinite(errs[:, 1]).mean() >= 0.95 and np.nanmean(np.abs(errs[:, 1])) <= 5.0 and np.nanmax(np.abs(errs[:, 1])) <= 12.0, f"straight vessels at 0 to 90 degrees to the radius, {len(errs)} crossings: found {np.isfinite(errs[:,1]).sum()}, mean absolute error {np.nanmean(np.abs(errs[:,1])):.1f} (tolerance 5), largest {np.nanmax(np.abs(errs[:,1])):.1f} degrees (12); mean error by angle (an angle cannot read below 0 or above 90): {by_tilt}")

# --------------------------------------------------------------------------- F: straightness
shapes = [("straight", None), ("arc of 300 um", ("arc", 300.0)), ("arc of 150 um", ("arc", 150.0)), ("wave 10 um at 150 um", ("wave", 10.0, 150.0)), ("wave 20 um at 150 um", ("wave", 20.0, 150.0)), ("wave 5 um at 100 um", ("wave", 5.0, 100.0))]
rows_f: dict = {}
for lumen, reads in ((30.0, 1.0), (12.0, 0.9)):
    for seed in (1, 2, 3):
        cv = synth.Canvas(320, UM)
        cv.bed(seed=300 + seed, spacing_um=70.0, spread=0.25, hole=(centre[0], centre[1], 270.0))
        expected = {}
        for k, (name, spec) in enumerate(shapes):
            angle = 60.0 * k + 10.0
            if spec is None:
                pts = synth.radial_line(centre, angle, 550.0, 1050.0)
                pts = np.linspace(pts[0], pts[1], 100)
            elif spec[0] == "arc":
                pts = synth.arc_through(centre, angle, 800.0, spec[1])
            else:
                pts = synth.wave_through(centre, angle, 800.0, spec[1], spec[2], phase=0.7 * seed)
            cv.tube(pts, lumen, reads)
            expected[name] = synth.length_over_chord(pts)
        res = spokes.measure(cv.picture(seed=seed), UM, centre=rc(centre), radii_mm=(0.8,))
        for k, (name, spec) in enumerate(shapes):
            got = [c["length_over_chord"] for c in res["crossings"] if near(c, 60.0 * k + 10.0, 0.8, 6.0) and c["brightness"] > 0.7]
            rows_f.setdefault((lumen, name), []).append((expected[name], got[0] if got else np.nan))
worst = 0.0
wrong_side = False
lines = []
for key, values in rows_f.items():
    v = np.array(values)
    err = np.nanmean(v[:, 1]) - v[:, 0].mean()
    if v[:, 0].mean() <= 1.05:
        worst = max(worst, abs(err)) if np.isfinite(err) else 9.0
    else:  # a strongly bent course: it must read as bent, and not more than 0.07 off
        wrong_side |= not (np.nanmin(v[:, 1]) > 1.05 and abs(err) <= 0.07)
    lines.append(f"{key[1]}, lumen {key[0]:.0f}: known {v[:,0].mean():.3f}, measured {np.nanmean(v[:,1]):.3f} ({np.isfinite(v[:,1]).sum()} of {len(v)})")
results["F detail"] = lines
check("F length over chord over 200 um", worst <= 0.03 and not wrong_side, f"courses known to have at most 1.05: largest error of the mean {worst:.3f} (tolerance 0.03); courses known to have more: read above 1.05 and within 0.07: {not wrong_side}; " + "; ".join(lines))

# --------------------------------------------------------------------------- G: a circle that leaves the picture
centre = (2350.0, 1500.0)
cv = synth.Canvas(320, UM)
cv.bed(seed=401, spacing_um=70.0, spread=0.25, hole=(centre[0], centre[1], 270.0))
for k in range(12):
    cv.tube(synth.radial_line(centre, 30.0 * k + 3.0, 300.0, 1500.0), 34.0, 1.0)
res = spokes.measure(cv.picture(seed=4), UM, centre=rc(centre))
line = []
ok = True
for radius, circle in res["circles"].items():
    if radius < 0.44:
        continue
    line.append(f"{radius:.2f} mm: {circle['share_of_circle']:.2f} of the circle used, {circle['stand_out']:.1f} per whole circle" if circle["counted"] else f"{radius:.2f} mm: {circle['share_of_circle']:.2f} used, not counted")
    if circle["counted"]:
        ok &= abs(circle["stand_out"] - 12.0) <= 2.5
check("G circle that leaves the picture", ok, "twelve vessels evenly round a zone 0.85 mm off the middle: " + "; ".join(line) + " (tolerance 2.5)")

# --------------------------------------------------------------------------- H: how bright must a thin vessel be
centre = (1500.0, 1500.0)
levels = [0.55, 0.65, 0.75, 0.85, 0.95]
rows_h: dict = {}
for seed in range(1, 5):
    cv = synth.Canvas(320, UM)
    cv.bed(seed=500 + seed, spacing_um=70.0, signal=0.5, spread=0.25, hole=(centre[0], centre[1], 270.0))
    for k, reads in enumerate(levels):
        cv.tube(synth.radial_line(centre, 72.0 * k + 11.0 * seed, 300.0, 1420.0), 12.0, reads)
    res = spokes.measure(cv.picture(seed=seed), UM, centre=rc(centre))
    for k, reads in enumerate(levels):
        for radius in (0.6, 0.8, 1.0, 1.2):
            got = [c for c in res["crossings"] if near(c, 72.0 * k + 11.0 * seed, radius, 3.0)]
            rows_h.setdefault(reads, []).append((bool(got and got[0]["stands_out"]), got[0]["excess"] if got else np.nan, got[0]["bed_brightness"] if got else np.nan, got[0]["bed_brightness_sd"] if got else np.nan, bool(got and spokes.is_spoke(got[0]))))
lines = []
for reads, values in rows_h.items():
    v = np.array(values, dtype=float)
    lines.append(f"reading {reads:.2f} V: stands out {v[:,0].mean():.2f} (excess {np.nanmean(v[:,1]):.1f}), counted as a spoke among all crossings {v[:,4].mean():.2f}")
results["H detail"] = lines
bed_level, bed_sd = float(np.nanmean([x[2] for v in rows_h.values() for x in v])), float(np.nanmean([x[3] for v in rows_h.values() for x in v]))
first, last = np.array(rows_h[levels[0]], dtype=float), np.array(rows_h[levels[-1]], dtype=float)
check("H thin straight vessels of rising brightness", first[:, 0].mean() <= 0.45 and last[:, 0].mean() >= 0.7 and last[:, 4].mean() >= 0.85, f"lumen 12 um on a bed that reads {bed_level:.2f} V with a spread of {bed_sd:.2f} V between crossings: " + "; ".join(lines))

# --------------------------------------------------------------------------- I: direction of a bed; thirty thin twigs
centre = (1500.0, 1500.0)
rows_i: dict = {"bed": [], "twigs": []}
for seed in range(1, 5):
    for name in ("bed", "twigs"):
        cv = synth.Canvas(320, UM)
        cv.bed(seed=600 + seed, spacing_um=70.0, spread=0.25, hole=(centre[0], centre[1], 270.0))
        cv.tube(np.array([[40.0, 45.0], [2960.0, 45.0]]), 50.0, 1.0)
        if name == "twigs":
            for k in range(30):
                cv.tube(synth.radial_line(centre, 12.0 * k + 3.0 + seed, 300.0, 1420.0), 14.0, 0.7)
        res = spokes.measure(cv.picture(seed=seed), UM, centre=rc(centre))
        for radius, circle in res["circles"].items():
            if radius > 0.44:
                rows_i[name].append((circle["all_share_within_20deg"], circle["all_cos2_mean"], circle["spokes_all_crossings"], circle["stand_out"], circle["crossings"]))
bi, ti = np.array(rows_i["bed"]), np.array(rows_i["twigs"])
check("I direction of a bed without direction; thirty thin spokes", abs(bi[:, 0].mean() - 0.34) <= 0.08 and bi[:, 2].mean() <= 1.5 and ti[:, 2].mean() >= 18.0, f"a bed without direction: {bi[:,0].mean():.2f} of its crossings within 20 degrees of the radius (expected for no direction 0.34), mean cos 2 angle {bi[:,1].mean():+.2f} (+0.33), {bi[:,2].mean():.1f} spokes per circle among {bi[:,4].mean():.0f} crossings; with thirty straight radial twigs of 14 um that read 0.70 V: {ti[:,2].mean():.1f} spokes per circle (30 are there), {ti[:,3].mean():.1f} stand out, {ti[:,0].mean():.2f} within 20 degrees, cos 2 angle {ti[:,1].mean():+.2f}")

OUT.write_text(json.dumps({"results": results, "failures": failures, "constants": {k: getattr(spokes, k) for k in ("PROMINENCE", "LEAST_PEAK", "TURN_COST", "LOST", "FOLLOW_UM", "SECTION_UM", "REACH_UM", "BED_REACH_UM", "BED_LEAST", "EXCESS", "CLIP", "ROUNDS", "WIDE_UM", "STRAIGHT", "SPOKE_DEG")}}, indent=1, default=float) + "\n")
print(f"{len(failures)} failures of {sum(1 for k in results if isinstance(results[k], dict) and 'ok' in results[k])} tests")
sys.exit(len(failures))
