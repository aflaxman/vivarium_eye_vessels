"""A sheet for myself: published deep pictures above, ours below, greys brought to one distribution.  python deep_side.py OUT.png OURS.png ..."""
import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles")
import numpy as np
from PIL import Image
import greys2
greys2.AWAY = 75
C = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/controls_deep/"
g = lambda p: np.asarray(Image.open(p).convert("L")); ref = g(C + "terheyden.png"); ours = sys.argv[2:]; n = max(4, len(ours)); s = 460
S = Image.new("L", (n * (s + 8), 2 * (s + 8)), 255)
for i, p in enumerate(("sacconi", "singer", "terheyden", "zheng")[:n]):
    S.paste(Image.fromarray(greys2.at_the_tissue(g(C + p + ".png"), ref)).resize((s, s), Image.BICUBIC), (i * (s + 8), 0))
for i, p in enumerate(ours):
    S.paste(Image.fromarray(greys2.at_the_tissue(g(p), ref)).resize((s, s), Image.BICUBIC), (i * (s + 8), s + 8))
S.save(sys.argv[1])
