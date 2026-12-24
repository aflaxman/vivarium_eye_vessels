"""python centre_sheet.py OUT.png PICTURE... : the middle 1.3 mm of pictures, enlarged, four a row"""
import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles")
import numpy as np
from PIL import Image
from greys2 import at_the_tissue
g = lambda p: np.asarray(Image.open(p).convert("L")); ref = g("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/controls_19/terheyden.png"); a = sys.argv[2:]; s, n = 460, 4; S = np.full((-(-len(a) // n) * (s + 8), n * (s + 8)), 255, np.uint8)
for i, p in enumerate(a):
    q = at_the_tissue(g(p), ref)[85:215, 85:215]; S[(i // n) * (s + 8) : (i // n) * (s + 8) + s, (i % n) * (s + 8) : (i % n) * (s + 8) + s] = np.asarray(Image.fromarray(q).resize((s, s), Image.BICUBIC))
Image.fromarray(S).save(sys.argv[1])
