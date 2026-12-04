"""Which rule of standing out: hits on known vessels against alarms on the bed, synthetic pictures."""
import numpy as np
import spokes, synth
UM = 9.375
def near(c, angle, tol=3.0):
    return abs((c["theta_deg"] - angle + 180.0) % 360.0 - 180.0) < tol
six = [(15, 30, 1.0), (75, 45, 1.0), (135, 26, 0.95), (195, 60, 1.0), (255, 35, 1.0), (315, 28, 0.95)]
medium = [(45, 20, 0.8), (165, 16, 0.75), (285, 12, 0.65), (105, 12, 0.75), (225, 22, 0.85), (345, 14, 0.7)]
rows = []  # (kind, lumen, reads, zb, zw, radius)
for seed in range(1, 9):
    centre = (1500.0 + 60.0 * np.cos(seed), 1500.0 + 60.0 * np.sin(seed))
    cv = synth.Canvas(320, UM)
    cv.bed(seed=100 + seed, spacing_um=70.0, spread=0.25, hole=(centre[0], centre[1], 270.0))
    cv.tube(np.array([[40.0, 45.0], [2960.0, 45.0]]), 50.0, 1.0)
    vessels = [(a + 7 * seed, l, r) for a, l, r in six + medium]
    for ang, lumen, reads in vessels:
        cv.tube(synth.radial_line(centre, ang, 300.0, 1420.0), lumen, reads)
    res = spokes.measure(cv.picture(seed=seed), UM)
    for c in res["crossings"]:
        if c["radius_mm"] < 0.44:
            continue
        hit = [(l, r) for a, l, r in vessels if near(c, a)]
        rows.append((1 if hit else 0, hit[0][0] if hit else 0, hit[0][1] if hit else 0, c["z_brightness"], c["z_width"], c["radius_mm"], c["brightness"], c["width_um"]))
a = np.array(rows)
bed = a[a[:, 0] == 0]; ves = a[a[:, 0] == 1]
circles = 8 * 5
rules = {
 "either z>=3": lambda x: (x[:, 3] >= 3) | (x[:, 4] >= 3),
 "either z>=3.5": lambda x: (x[:, 3] >= 3.5) | (x[:, 4] >= 3.5),
 "either z>=4": lambda x: (x[:, 3] >= 4) | (x[:, 4] >= 4),
 "both z>=2, or either >=4": lambda x: ((x[:, 3] >= 2) & (x[:, 4] >= 2)) | (x[:, 3] >= 4) | (x[:, 4] >= 4),
 "both z>=1.5, or either >=4": lambda x: ((x[:, 3] >= 1.5) & (x[:, 4] >= 1.5)) | (x[:, 3] >= 4) | (x[:, 4] >= 4),
 "sum of z >= 4 (both >0)": lambda x: ((x[:, 3] + x[:, 4]) >= 4) & (x[:, 3] > 0) & (x[:, 4] > 0),
 "z_b>=3 or z_w>=4": lambda x: (x[:, 3] >= 3) | (x[:, 4] >= 4),
 "z_b>=4 or z_w>=3": lambda x: (x[:, 3] >= 4) | (x[:, 4] >= 3),
}
print("bed crossings", len(bed), "per circle", len(bed) / circles, "; vessel crossings", len(ves))
print("bed: z_b pct 90/97.5/99/99.9", np.round(np.percentile(bed[:, 3], [90, 97.5, 99, 99.9]), 2), " z_w:", np.round(np.percentile(bed[:, 4], [90, 97.5, 99, 99.9]), 2))
for name, f in rules.items():
    line = f"{name:28s} alarms per circle {f(bed).sum() / circles:5.2f} | hit rate by vessel:"
    for lumen, reads in sorted(set((l, r) for _, l, r in six + medium)):
        sel = ves[(ves[:, 1] == lumen) & (ves[:, 2] == reads)]
        line += f" {lumen:.0f}um/{reads:.2f}: {f(sel).mean():.2f}"
    print(line)
for lumen, reads in sorted(set((l, r) for _, l, r in six + medium)):
    sel = ves[(ves[:, 1] == lumen) & (ves[:, 2] == reads)]
    print(f"   vessel {lumen:.0f} um reads {reads:.2f}: n {len(sel)} z_b {np.median(sel[:,3]):.1f} z_w {np.median(sel[:,4]):.1f} brightness {np.median(sel[:,6]):.2f} width {np.median(sel[:,7]):.1f}")
print("   bed brightness %.2f width %.1f" % (np.median(bed[:, 6]), np.median(bed[:, 7])))
