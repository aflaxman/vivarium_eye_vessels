"""Close crops at places chosen by a rule: the windows of W pixels with the least wide vessel, no
nearer than 0.6 mm to the dark centre, at most two a picture that do not overlap.
   python plain_spots.py OUT.png W Z K NAME=PICTURE ...   (K a picture)"""
import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from uneven import at_the_tissue, belt, grey, reference
out, w, z, many = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
ims = []
for g in sys.argv[5:]:
    n, path = g.split("=", 1)
    raw = grey(path); p = at_the_tissue(raw, reference)
    d = ndimage.distance_transform_edt(~belt.zone_of(raw))
    wide = ndimage.binary_opening(ndimage.gaussian_filter(p / 255.0, 2.0) > 0.52, iterations=1).astype(float)
    cost = ndimage.uniform_filter(wide, w, mode="constant", cval=1.0) + 10.0 * ndimage.uniform_filter((d < 40).astype(float), w, mode="constant", cval=1.0)
    h = w // 2
    cost[:h + 38] = 9; cost[-h:] = 9; cost[:, :h] = 9; cost[:, -h:] = 9
    for k in range(many):
        i, j = np.unravel_index(cost.argmin(), cost.shape)
        ims.append((f"{n} {j - h},{i - h}", Image.fromarray(p[i - h : i - h + w, j - h : j - h + w]).resize((w * z, w * z), Image.BICUBIC)))
        cost[max(0, i - w) : i + w, max(0, j - w) : j + w] = 9
per = 4
rows = (len(ims) + per - 1) // per
s = Image.new("L", (per * (w * z + 8), rows * (w * z + 18)), 70); q = ImageDraw.Draw(s)
for k, (n, i) in enumerate(ims):
    s.paste(i, ((k % per) * (w * z + 8), (k // per) * (w * z + 18))); q.text(((k % per) * (w * z + 8) + 4, (k // per) * (w * z + 18) + w * z + 3), n, fill=240)
s.save(out); print(s.size)
