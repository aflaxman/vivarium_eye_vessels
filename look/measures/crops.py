"""Squares of pictures at the tissue scale, enlarged. python crops.py OUT.png SIDE ZOOM PER_ROW NAME=PIC:x,y ..."""
import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
from PIL import Image, ImageDraw
from uneven import at_the_tissue, grey, reference
out, w, z, per = sys.argv[1], *(int(v) for v in sys.argv[2:5]); ims = []
for g in sys.argv[5:]:
    n, tail = g.split("=", 1); path, at = tail.rsplit(":", 1); x, y = (int(v) for v in at.split(","))
    ims.append((n, Image.fromarray(at_the_tissue(grey(path), reference)[y : y + w, x : x + w]).resize((w * z, w * z), Image.BICUBIC)))
rows = (len(ims) + per - 1) // per
s = Image.new("L", (per * (w * z + 8), rows * (w * z + 16)), 70); d = ImageDraw.Draw(s)
for k, (n, i) in enumerate(ims):
    s.paste(i, ((k % per) * (w * z + 8), (k // per) * (w * z + 16))); d.text(((k % per) * (w * z + 8) + 4, (k // per) * (w * z + 16) + w * z + 3), n, fill=240)
s.save(out); print(s.size)
