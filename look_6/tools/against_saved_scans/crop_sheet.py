"""crop_sheet.py OUT.png ROW COL SIDE TIMES COLUMNS PICTURE ... : the same window (row, column, side in pixels) of every picture, enlarged without smoothing."""
import sys, numpy as np
from PIL import Image
r, c, s, k, n = (int(v) for v in sys.argv[2:7]); T = [np.pad(np.kron(np.asarray(Image.open(p).convert("L"))[r : r + s, c : c + s], np.ones((k, k), np.uint8)), 5, constant_values=128) for p in sys.argv[7:]]
while len(T) % n: T.append(np.full_like(T[0], 128))
Image.fromarray(np.vstack([np.hstack(T[i : i + n]) for i in range(0, len(T), n)])).save(sys.argv[1])
