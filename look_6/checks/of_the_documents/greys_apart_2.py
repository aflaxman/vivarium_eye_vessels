"""greys_apart_2.py : the mean grey of the tissue 0.15 mm and more from the rim of the dark middle: its standard deviation over the
published pictures (printed: 15.4 (9.0) and 19.0 (5.7)) and over the scans that readers saw."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as nd
S = Path("SCRATCH")
sys.path.insert(0, str(S / "rows_w3/deep/scripts"))
import scatter
def grey(p, far, corner):
    im = np.asarray(Image.open(p).convert("L")).astype(float)
    if im.shape != (300, 300):
        im = np.asarray(Image.open(p).convert("L").resize((300, 300), Image.LANCZOS)).astype(float)
    m, um = scatter.middle(im / 255.0)
    r = np.where(m, -1.0, nd.distance_transform_edt(~m) * um)
    keep = r >= far
    if corner:
        keep &= ~scatter.CORNER
    return im[keep].mean()
for far in (0.0, 60.0, 150.0):
    for corner in (False, True):
        for slab, suffix in (("up", ""), ("deep", "_deep")):
            v = np.array([grey(S / "real" / slab / f"{n}.png", far, corner) for n in ("sacconi", "singer", "terheyden", "zheng")])
            line = f"{far:5.0f} um corner out {corner!s:5} {slab:4} published {np.round(v, 1)} sd {v.std(ddof=1):.2f} ({np.sort(v)[:-1].std(ddof=1):.2f})"
            for name, folder, eyes in (("final", "/dev/shm/d/final", (400, 403, 406, 407, 416, 417, 423, 424, 431)),):
                got = np.array([grey(Path(folder) / f"pk_{e}{suffix}.png", far, corner) for e in eyes])
                line += f" | {name} {np.round(got, 1)} sd {got.std(ddof=1):.2f}"
            print(line, flush=True)
