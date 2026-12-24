"""Square pieces of pictures at one enlargement and one distribution of greys: python crops.py OUT SIDE_PX TIMES COLUMNS PICTURE:x,y ...   (x, y: upper left corner, pixels of 10 um)"""
import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles")
import numpy as np
from PIL import Image
from greys2 import at_the_tissue
g = lambda p: np.asarray(Image.open(p).convert("L")); ref = g("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/controls_19/terheyden.png")
out, side, times, cols = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]); a = sys.argv[5:]; s = side * times; rows = -(-len(a) // cols); S = np.full((rows * (s + 8), cols * (s + 8)), 255, np.uint8)
for i, q in enumerate(a):
    p, at = q.rsplit(":", 1); x, y = (int(v) for v in at.split(",")); c = at_the_tissue(g(p), ref)[y : y + side, x : x + side]; r, k = i // cols, i % cols; S[r * (s + 8) : r * (s + 8) + s, k * (s + 8) : k * (s + 8) + s] = np.asarray(Image.fromarray(c).resize((s, s), Image.BICUBIC))
Image.fromarray(S).save(out)
