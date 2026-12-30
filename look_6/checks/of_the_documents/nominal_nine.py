"""nominal_nine.py FOLDER : by how much the mean grey of the tissue strays over the nominal scans of the nine eyes of 7.9 (as forty.py reads it)."""
import sys, numpy as np
from pathlib import Path
from PIL import Image
from scipy import ndimage as nd
S = Path("SCRATCH"); sys.path[:0] = [str(S / "tools"), str(S / "rows_w3/deep/scripts")]
import scatter
for f in sys.argv[1:]:
    rows = []
    for e in (355, 357, 369, 377, 382, 384, 387, 393, 399):
        one = []
        for tail in ("", "_deep"):
            im = np.asarray(Image.open(f"{f}/pk_{e}{tail}.png").convert("L")).astype(float); m, um = scatter.middle(im / 255.0)
            r = np.where(m, -1.0, nd.distance_transform_edt(~m) * um); one.append(float(im[(r >= 150.0) & ~scatter.CORNER].mean()))
        rows.append(one)
    v = np.array(rows); print(f, "sd", v.std(axis=0, ddof=1).round(2), "mean", v.mean(axis=0).round(1))
