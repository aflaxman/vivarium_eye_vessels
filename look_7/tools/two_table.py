"""two_table.py NAME=STATS.npz ... : the numbers of the net and of the courses on means of two scans of one eye: the five saved pairs (mean_saved.npz) beside layouts of mine; distances in spreads of the 68 saved single scans."""
import sys
import numpy as np
S = np.load("/dev/shm/d/fit/mean_saved.npz", allow_pickle=True); A = np.load("/dev/shm/d/fit/all_saved.npz", allow_pickle=True); names = [str(n) for n in S["names"]]; an = [str(n) for n in A["names"]]
want = ["shape knots_per_mm_near", "shape knots_per_mm_far", "shape piece_mean_near", "shape piece_mean_far", "shape piece_by_length_near", "shape piece_by_length_far", "shape tree_by_length_far", "shape ends_per_mm_near", "shape ends_per_mm_far", "shape small_loops_near", "shape small_loops_far", "shape loops_far", "shape density_300_450", "shape turn_50", "shape turn_100", "shape together_40_far", "shape together_160_far", "shape onward_60", "shape onward_300", "shape beside_300", "shape hole_p95_far", "shape hole_p99_far", "shape along_rim_300_600", "stars point8_60", "stars point8_120", "stars point8_180", "stars point8_250", "stars point8_330", "stars sectors8_180", "stars agree_100", "stars agree_150", "stars agree_250", "stars agree_400"]
V = {a.split("=")[0]: np.load(a.split("=")[1], allow_pickle=True)["v"] for a in sys.argv[1:]}
print(f"{'':28s}{'saved':>8s}{'(5 pairs)':>9s}" + "".join(f"{n[:7]:>8s}" for n in V))
for w in want:
    if w not in names: print(w, "?"); continue
    k = names.index(w); s = S["v"][:, k]; j = an.index(w); sd = np.nanstd(A["v"][:, j], ddof=1); print(f"{w:28s}{np.nanmean(s):8.3f} {np.nanstd(s, ddof=1):7.3f} " + "".join(f"{np.nanmean(v[:, k]):8.3f}" for v in V.values()) + "    " + " ".join(f"{(np.nanmean(v[:, k]) - np.nanmean(s)) / sd:+5.1f}" for v in V.values()))
