import sys
import numpy as np
from PIL import Image
import field as F
import strands as S
out = F.build(6001, (0.0, 0.0), 3.0, 0.4, {'strands': {'svp': {}, 'icp': {}, 'dcp': {'link_every': 3.2, 'link_gap': 2.2}}})
lat = out["lattice"]
for name in ("svp", "icp"):
    bed = out["beds"][name]
    h = np.where(bed.valid, bed.height, np.nan)
    img = np.zeros(lat.shape + (3,), np.uint8)
    img[..., 1] = np.where(bed.valid, 60 + 150 * np.clip(bed.height, 0, 1), 0).astype(np.uint8)
    img[bed.price == 0] = (40, 0, 40)
    img[(bed.price > 1)] = (90, 90, 0)
    for xy, colour in ((bed.struct_xy["feed"], (255, 60, 60)), (bed.struct_xy["drain"], (80, 140, 255))):
        r, c = lat.node(xy[:, 0], xy[:, 1])
        img[r, c] = colour
    kept = bed.xy[bed.keep]
    r, c = lat.node(kept[:, 0], kept[:, 1])
    img[r, c] = (255, 255, 255)
    # crop to the 3 mm field
    r0, c0 = lat.node(np.array([-1.5]), np.array([-1.5]))
    r1, c1 = lat.node(np.array([1.5]), np.array([1.5]))
    crop = img[int(r0[0]):int(r1[0]), int(c0[0]):int(c1[0])][::-1]
    Image.fromarray(crop).resize((crop.shape[1] * 4, crop.shape[0] * 4), Image.NEAREST).save(f"{sys.argv[1]}_{name}.png")
    print(name, "valid share", float(bed.valid.mean()), "price0", float((bed.price == 0).mean()), "phi range in valid", float(np.nanmin(h)), float(np.nanmax(h)),
          "traced strands", len(bed.first), "laid", int((bed.hi >= bed.lo).sum()))
