"""Crops as the readers saw them (greys matched, three times enlarged), side by side.
   python as_readers.py OUT.png W NAME=PICTURE:x,y ..."""
import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
from PIL import Image, ImageDraw
from uneven import at_the_tissue, grey, reference
out, w = sys.argv[1], int(sys.argv[2])
ims = []
for g in sys.argv[3:]:
    n, tail = g.split("=", 1); path, at = tail.rsplit(":", 1); x, y = (int(v) for v in at.split(","))
    p = at_the_tissue(grey(path), reference)
    ims.append((n, Image.fromarray(p).resize((900, 900), Image.BICUBIC).crop((3 * x, 3 * y, 3 * (x + w), 3 * (y + w)))))
s = Image.new("L", (len(ims) * (3 * w + 8), 3 * w + 20), 70); d = ImageDraw.Draw(s)
for k, (n, i) in enumerate(ims):
    s.paste(i, (k * (3 * w + 8), 0)); d.text((k * (3 * w + 8) + 4, 3 * w + 4), n, fill=240)
s.save(out); print(s.size)
