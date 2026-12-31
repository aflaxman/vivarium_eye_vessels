"""lay_table.py SHAPE.json STARS.json [SHAPE2.json STARS2.json ...]: the rows of the lines' layout, saved scans (middle and 10 to 90 %) beside every version; the real rows from /dev/shm/d/deep4/shape.json and /dev/shm/d/deep5/stars_0.json."""
import json, sys, numpy as np
A = json.load(open("/dev/shm/d/deep4/shape.json")); B = json.load(open("/dev/shm/d/deep5/stars_0.json")); D = {"real": [A["real"], B["real"]]}; order = ["real"]
for s, t in zip(sys.argv[1::2], sys.argv[2::2]):
    s, t = json.load(open(s)), json.load(open(t))
    for n in s: D[n] = [s[n], t.get(n, {})]; order.append(n)
ROWS = [(1, m) for m in ("point8_60", "point8_120", "point8_180", "point8_250", "point8_330", "sectors8_180", "agree_150", "agree_400", "strength_fall", "next_mean")] + [(0, m) for m in ("along_rim_60_150", "along_rim_150_300", "along_rim_300_600", "density_0_60", "density_60_150", "density_150_300", "density_300_450", "dark_area", "dark_width", "dark_height", "small_loops_far", "loops_far", "knots_per_mm_near", "knots_per_mm_far", "piece_mean_far", "piece_by_length_far", "tree_by_length_far", "ends_per_mm_far", "turn_50", "turn_100", "together_40_far", "together_160_far", "onward_60", "onward_300", "beside_300", "hole_p95_far", "hole_p99_far", "steep_over_flat")]
val = lambda n, j, m: np.array([v[m] for v in D[n][j].values() if np.isfinite(v.get(m, np.nan))])
print(f"{'':20s}{'saved (10 to 90 %)':>28s}" + "".join(f"{n[:9]:>10s}" for n in order[1:]))
for j, m in ROWS:
    r = val("real", j, m); line = f"{m:20s}{np.median(r):10.3f} ({np.percentile(r, 10):6.3f} {np.percentile(r, 90):7.3f})"; sd = (np.percentile(r, 84) - np.percentile(r, 16)) / 2
    for n in order[1:]:
        v = val(n, j, m); line += f"{np.median(v):8.3f}{'*' if abs(np.median(v) - np.median(r)) > sd else '.' if abs(np.median(v) - np.median(r)) > 0.5 * sd else ' '} " if len(v) else f"{'-':>10s}"
    print(line)
