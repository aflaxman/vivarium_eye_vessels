"""False alarms on a bed alone, and what the twelve converging vessels do to the bed statistics."""
import numpy as np
import spokes, synth
UM = 9.375
def rc(c): return (c[1] / UM - 0.5, c[0] / UM - 0.5)
allz = []
for seed in range(1, 7):
    centre = (1500.0 + 60.0 * np.cos(seed), 1500.0 + 60.0 * np.sin(seed))
    cv = synth.Canvas(320, UM)
    cv.bed(seed=100 + seed, spacing_um=70.0, spread=0.25, hole=(centre[0], centre[1], 270.0))
    res = spokes.measure(cv.picture(seed=seed), UM)
    for c in res["crossings"]:
        if c["radius_mm"] > 0.44:
            allz.append((c["z_brightness"], c["z_width"], c["brightness"], c["width_um"], c["bed_brightness_sd"], c["bed_width_sd_um"], c["length_over_chord"]))
a = np.array(allz)
print("bed alone: n", len(a), "by brightness z>=3:", int((a[:,0] >= 3).sum()), "by width z>=3:", int((a[:,1] >= 3).sum()), "either:", int(((a[:,0] >= 3) | (a[:,1] >= 3)).sum()))
for zt in (3.0, 3.5, 4.0, 5.0):
    print("  Z", zt, "brightness", int((a[:,0] >= zt).sum()), "width", int((a[:,1] >= zt).sum()))
print("  bed sd brightness %.3f width %.2f; brightness pct 50/90/99: %s width: %s" % (np.median(a[:,4]), np.median(a[:,5]), np.round(np.percentile(a[:,2], [50, 90, 99]), 2), np.round(np.percentile(a[:,3], [50, 90, 99]), 1)))
print("  length over chord of bed crossings: finite share %.2f, pct 10/50/90 %s, share <= 1.03: %.3f" % (np.isfinite(a[:,6]).mean(), np.round(np.nanpercentile(a[:,6], [10, 50, 90]), 3), np.nanmean(a[:,6] <= 1.03)))
