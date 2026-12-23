"""The picture and, beside it, the arterioles and venules under it by their lumen: red arterial, blue
venous, the brightness by lumen (12 um dark, 40 um bright), the width to scale; capillaries are left out.
   python ends_map.py OUT.png NET.pkl PICTURE x0 y0 w   (pixels of 10 um)"""
import pickle, sys
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
import chain
import numpy as np
from PIL import Image, ImageDraw
from uneven import at_the_tissue, grey, reference
out, net, pic = sys.argv[1:4]
x0, y0, w = (int(v) for v in sys.argv[4:7])
nodes, seg, meta, grid = pickle.load(open(net, "rb"))
Z = 1200 // w
p = at_the_tissue(grey(pic), reference)[y0 : y0 + w, x0 : x0 + w]
a = Image.fromarray(p).resize((w * Z, w * Z), Image.BICUBIC).convert("RGB")
b = Image.new("RGB", (w * Z, w * Z), (0, 0, 0)); d = ImageDraw.Draw(b)
xy = nodes[["x", "y"]].to_numpy()
px = np.column_stack([(xy[:, 0] + 1.5) * 100 - x0, (1.5 - xy[:, 1]) * 100 - y0]) * Z
s = seg[seg.role.isin((0, 1, 2, 3))]
um = 2000 * s.radius.to_numpy()
for k in np.argsort(um):
    r = s.iloc[k]
    u = um[k]
    t = float(np.clip((u - 9) / 26, 0.12, 1.0))
    c = (int(255 * t), int(70 * t), int(60 * t)) if r.kind == 1 else (int(70 * t), int(120 * t), int(255 * t))
    if r.role in (0, 1):
        c = tuple(min(255, v + 60) if v < 200 else v for v in c)
    d.line([tuple(px[int(r.a)]), tuple(px[int(r.b)])], fill=c, width=max(1, int(round(u / 10 * Z))))
s2 = Image.new("RGB", (2 * w * Z + 10, w * Z), (70, 70, 70)); s2.paste(a, (0, 0)); s2.paste(b, (w * Z + 10, 0)); s2.save(out); print(s2.size)
