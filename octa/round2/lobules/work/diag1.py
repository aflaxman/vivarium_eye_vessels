import sys
import numpy as np
import field as F
out = F.build(6001, (0.0, 0.0), 3.0, 0.4)
for name in ("svp", "icp", "dcp"):
    bed = out["beds"][name]
    turn_by_level = {0: [], 1: [], 2: []}
    for k in np.flatnonzero(bed.hi >= bed.lo + 4):
        pts = bed.xy[bed.first[k] + bed.lo[k] : bed.first[k] + bed.hi[k] + 1]
        d = np.diff(pts, axis=0)
        ang = np.arctan2(d[:, 1], d[:, 0])
        turn = np.abs((np.diff(ang) + np.pi) % (2 * np.pi) - np.pi)
        turn_by_level[int(bed.level[k])].append(turn)
    for lev, t in turn_by_level.items():
        if t:
            t = np.concatenate(t)
            print(name, "level", lev, "strands", len(turn_by_level[lev]), "mean turn per step (deg)", round(float(np.degrees(t.mean())), 1), "p90", round(float(np.degrees(np.percentile(t, 90))), 1), "share over 30 deg", round(float((t > np.radians(30)).mean()), 3))
    length = [(bed.hi[k] - bed.lo[k]) * 0.008 for k in np.flatnonzero(bed.hi >= bed.lo)]
    print(name, "strand length mm: median", round(float(np.median(length)), 3), "mean", round(float(np.mean(length)), 3), "kept points", int(bed.keep.sum()))
