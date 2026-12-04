import numpy as np
import spokes, synth, overlay
UM = 9.375
def near(c, angle, tol=3.0):
    return abs((c["theta_deg"] - angle + 180.0) % 360.0 - 180.0) < tol
six = [(15, 30, 1.0), (75, 45, 1.0), (135, 26, 0.95), (195, 60, 1.0), (255, 35, 1.0), (315, 28, 0.95)]
medium = [(45, 20, 0.8), (165, 16, 0.75), (285, 12, 0.65), (105, 12, 0.75), (225, 22, 0.85), (345, 14, 0.7)]
for seed in range(1, 9):
    centre = (1500.0 + 60.0 * np.cos(seed), 1500.0 + 60.0 * np.sin(seed))
    cv = synth.Canvas(320, UM)
    cv.bed(seed=100 + seed, spacing_um=70.0, spread=0.25, hole=(centre[0], centre[1], 270.0))
    cv.tube(np.array([[40.0, 45.0], [2960.0, 45.0]]), 50.0, 1.0)
    vessels = [(a + 7 * seed, l, r) for a, l, r in six + medium]
    for ang, lumen, reads in vessels:
        cv.tube(synth.radial_line(centre, ang, 300.0, 1420.0), lumen, reads)
    img = cv.picture(seed=seed)
    res = spokes.measure(img, UM)
    found = {}
    for c in res["crossings"]:
        if c["radius_mm"] < 0.44: continue
        if near(c, 15 + 7 * seed):
            found[c["radius_mm"]] = c
    line = f"seed {seed}:"
    for r in (0.45, 0.6, 0.8, 1.0, 1.2):
        c = found.get(r)
        line += f" | {r}: " + ("none" if c is None else f"b {c['brightness']:.2f} z {c['z_brightness']:.1f} (bed {c['bed_brightness']:.2f}+-{c['bed_brightness_sd']:.2f}) w {c['width_um']:.0f} z {c['z_width']:.1f} (bed {c['bed_width_um']:.0f}+-{c['bed_width_sd_um']:.1f})")
    print(line)
    if seed == 2:
        overlay.overlay(img, res).save("work/look/try6_seed2.png")
