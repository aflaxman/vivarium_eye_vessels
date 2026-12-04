"""The centre (or another part) of the slabs of one eye beside the same part of a real scan, enlarged.
usage: crop_look.py PREFIX REAL OUT [cx cy half] (fractions of the picture; default the centre, half 0.2)"""
import sys
import numpy as np
from PIL import Image
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round2/sprouts/work")
import renderlib as RL
import drawlib as D
OCTA = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/"
prefix, real, out = sys.argv[1], sys.argv[2], sys.argv[3]
cx, cy, half = (float(v) for v in sys.argv[4:7]) if len(sys.argv) > 6 else (0.5, 0.5, 0.2)
z = 4
def crop(a, centre=None):
    a = np.asarray(a)
    n = a.shape[0]
    fx, fy = centre if centre is not None else (cx, cy)
    i0, j0 = int(round((fy - half) * n)), int(round((fx - half) * n))
    i0, j0 = max(0, min(i0, n - int(2 * half * n))), max(0, min(j0, n - int(2 * half * n)))
    part = a[i0:i0 + int(2 * half * n), j0:j0 + int(2 * half * n)]
    return Image.fromarray(np.kron(part, np.ones((z, z), np.uint8)))
def realim(kind):
    with Image.open(OCTA + f"data/octagon/unpacked/OCTAGON2.0/health_labeled/{real}/angio3{kind}.tif") as im:
        return np.asarray(im.convert("L"))
def dark_centre(a):  # where the zone of the real scan is: the darkest spot of the smoothed slab
    from scipy import ndimage
    s = ndimage.uniform_filter(a.astype(float), 40)
    n = a.shape[0]
    s[: n // 5] = s[-n // 5:] = 1e9
    s[:, : n // 5] = s[:, -n // 5:] = 1e9
    i, j = np.unravel_index(np.argmin(s), s.shape)
    return j / n, i / n
full = RL.render(prefix, "triton_3mm", seed=1)
lost = RL.render(prefix, "triton_3mm", seed=1, lose=True)
lab = RL.render_label(prefix, "triton_3mm", seed=1)
rows = []
rc = dark_centre(realim("superf")) if (cx, cy) == (0.5, 0.5) else None
for slab, kind in (("superficial", "superf"), ("deep", "prof")):
    rows.append(D.row([D.label(crop(full.images[slab]), f"sim {slab}, all, depth rule"), D.label(crop(lost.images[slab]), f"sim {slab}, crude loss"),
                       D.label(crop(realim(kind), rc), f"real {slab}"), D.label(crop(lab.images[slab]), f"sim {slab}, all, by label")]))
D.column(rows).save(out)
