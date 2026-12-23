"""The dark centre enlarged with its greys drawn out (0 to 70 of 255). python dark.py OUT W Z NAME=PIC:x,y ..."""
import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
import numpy as np
from PIL import Image, ImageDraw
from uneven import at_the_tissue, grey, reference
out, w, z = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); ims = []
for g in sys.argv[4:]:
    n, tail = g.split("=", 1); path, at = tail.rsplit(":", 1); x, y = (int(v) for v in at.split(","))
    p = at_the_tissue(grey(path), reference)[y : y + w, x : x + w].astype(float)
    p = np.clip(p / 70.0 * 255.0, 0, 255).astype(np.uint8)
    ims.append((n, Image.fromarray(p).resize((w * z, w * z), Image.BICUBIC)))
per = 4; rows = (len(ims) + per - 1) // per
s = Image.new("L", (per * (w * z + 8), rows * (w * z + 18)), 70); d = ImageDraw.Draw(s)
for k, (n, i) in enumerate(ims):
    s.paste(i, ((k % per) * (w * z + 8), (k // per) * (w * z + 18))); d.text(((k % per) * (w * z + 8) + 4, (k // per) * (w * z + 18) + w * z + 3), n, fill=240)
s.save(out); print(s.size)
