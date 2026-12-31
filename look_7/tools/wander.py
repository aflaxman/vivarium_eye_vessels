"""wander.py NAME=PATTERN[:KEYS] ... : how far the rows of superficial pictures lie aside of each other (line_wander of the package, pixels), rows one and two apart, along and across; and the same of the turned picture (the check)."""
import glob, sys
sys.path.insert(0, "SCRATCH/mend/src")
import numpy as np
from PIL import Image
from vivarium_eye_vessels.vnv.octa_measures import line_wander
for arg in sys.argv[1:]:
    n, p = arg.split("=", 1); p, _, keys = p.partition(":"); R = []
    for f in ([p.replace("*", k) for k in keys.split(",")] if keys else sorted(glob.glob(p))):
        a = np.asarray(Image.open(f).convert("L"), float); w, t = line_wander(a, (1, 2, 3)), line_wander(a.T, (1, 2, 3)); R.append(np.r_[w["along_px"], w["across_px"], t["along_px"], t["across_px"]])
    R = np.array(R); print(f"{n:10s} {len(R):3d} along " + " ".join(f"{x:5.2f}" for x in np.median(R, 0)[:3]) + "  across " + " ".join(f"{x:5.2f}" for x in np.median(R, 0)[3:6]) + "  | turned " + " ".join(f"{x:5.2f}" for x in np.median(R, 0)[6:]) + "   | 10th-90th of along 1: " + " ".join(f"{x:5.2f}" for x in np.percentile(R[:, 0], [10, 90])))
