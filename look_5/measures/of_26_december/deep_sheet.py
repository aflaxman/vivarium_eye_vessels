"""deep_sheet.py FOLDER OUT.png [Y X W]: a square of W px at (Y, X) of the four published deep pictures (above) and of four eyes of a folder (below), four times enlarged"""
import sys
A = sys.argv[1:]; sys.argv = ["x"]; sys.path[:0] = ["/dev/shm/look2"]
import numpy as np
from PIL import Image
from lab4 import PAIRS, get
F, O = A[:2]; Y, X, W = (int(v) for v in A[2:5]) if len(A) > 4 else (190, 190, 100)
top = [np.asarray(get(b), float) for a, b in PAIRS.values()]
low = [np.asarray(get(f"{F}/pk_{e}_deep.png"), float) for e in (197, 203, 207, 212)]
k = 480; S = Image.new("L", (4 * (k + 8), 2 * (k + 8)), 255)
for i, r in enumerate((top, low)):
    for j, p in enumerate(r):
        S.paste(Image.fromarray(np.clip(p[Y:Y + W, X:X + W], 0, 255).astype("uint8")).resize((k, k), Image.LANCZOS), (j * (k + 8), i * (k + 8)))
S.save(O); print(O, list(PAIRS))
