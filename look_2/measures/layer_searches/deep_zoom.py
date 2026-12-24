"""Squares of 0.9 mm of deep pictures, enlarged, greys brought to one distribution: python deep_zoom.py OUT.png X,Y NAME=PICTURE ... (rows of three)"""
import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles")
import numpy as np
from PIL import Image
import greys2
greys2.AWAY = 75
g = lambda p: np.asarray(Image.open(p).convert("L")); ref = g("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/controls_deep/terheyden.png"); x, y = (int(v) for v in sys.argv[2].split(",")); a = sys.argv[3:]; s = 600; n = 3
S = Image.new("L", (n * (s + 8), -(-len(a) // n) * (s + 8)), 255)
for i, q in enumerate(a):
    p = greys2.at_the_tissue(g(q.split("=")[1]), ref)[y : y + 90, x : x + 90]; S.paste(Image.fromarray(p).resize((s, s), Image.BICUBIC), ((i % n) * (s + 8), (i // n) * (s + 8)))
S.save(sys.argv[1])
