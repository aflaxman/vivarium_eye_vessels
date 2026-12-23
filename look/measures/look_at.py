"""A square of 1 mm of a network beside its picture.

    python look_at.py OUT.png SETTINGS.json EYE SEED x,y [x,y ...]        (upper left in pixels of 10 um)
Red, blue: the eye's own vessels; orange, light blue: branches; white: lines of the superficial bed;
green: deeper beds and what joins them.
"""
import json, sys
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
import numpy as np
from PIL import Image, ImageDraw
import chain
from uneven import at_the_tissue, reference
out, s, eye, seed, places = sys.argv[1], json.load(open(sys.argv[2])), sys.argv[3], int(sys.argv[4]), sys.argv[5:]
made = chain.built(eye, s)
raw = chain.as_print(chain.scanned(made, s, seed))
nodes, seg, meta, grid = made
xy = nodes[["x", "y"]].to_numpy()
a, b, r, kind, bed, role = (seg[k].to_numpy() for k in ("a", "b", "radius", "kind", "bed", "role"))
W, S = 700, 2
sheet = Image.new("RGB", (len(places) * (W + 6), 2 * (W + 6)), (70, 70, 70))
order = np.lexsort((r, np.where(role <= 1, 3, np.where(np.isin(role, (2, 3)), 2, np.where(bed == 1, 1, 0)))))
for k, at in enumerate(places):
    px, py = (int(v) for v in at.split(","))
    x0, y1 = -1.5 + px * 0.01, 1.5 - py * 0.01
    im = Image.new("RGB", (W * S, W * S), (8, 8, 10)); pen = ImageDraw.Draw(im); f = W * S / 1.0
    near = (np.abs(xy[a, 0] - x0 - 0.5) < 0.56) & (np.abs(xy[a, 1] - y1 + 0.5) < 0.56)
    for i in order[near[order]]:
        if role[i] <= 1: c = (225, 45, 35) if kind[i] == 1 else (40, 85, 235)
        elif role[i] in (2, 3): c = (255, 150, 90) if kind[i] == 1 else (110, 170, 255)
        elif bed[i] == 1: c = (225, 225, 225)
        elif bed[i] == 0: c = (150, 120, 150)
        else: c = (45, 105, 55)
        pen.line([((xy[u, 0] - x0) * f, (y1 - xy[u, 1]) * f) for u in (a[i], b[i])], fill=c, width=max(2, int(round(2 * r[i] * f))))
    sheet.paste(im.resize((W, W), Image.LANCZOS), (k * (W + 6), 0))
    p = at_the_tissue(raw, reference)[py : py + 100, px : px + 100]
    sheet.paste(Image.fromarray(p).resize((W, W), Image.BICUBIC).convert("RGB"), (k * (W + 6), W + 6))
sheet.save(out); print(out, sheet.size)
