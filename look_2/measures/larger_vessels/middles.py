"""The dark middles of deep pictures as the readers saw them, brightened alike: python middles.py OUT PICTURE:x,y ..."""
import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p")
import numpy as np
from PIL import Image
from deep_signs import G, as_shown
out = sys.argv[1]; a = sys.argv[2:]; side, t, cols = 80, 6, 4; s = side * t; S = np.full((-(-len(a) // cols) * (s + 8), cols * (s + 8)), 255, np.uint8)
for i, q in enumerate(a):
    p, at = q.rsplit(":", 1); x, y = (int(v) for v in at.split(",")); c = np.clip(as_shown(G(p))[y : y + side, x : x + side] * 2.2, 0, 255).astype(np.uint8); r, k = divmod(i, cols); S[r * (s + 8) : r * (s + 8) + s, k * (s + 8) : k * (s + 8) + s] = np.asarray(Image.fromarray(c).resize((s, s), Image.BICUBIC))
Image.fromarray(S).save(out)
