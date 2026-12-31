"""side.py OUT ZOOM X:Y:W COLS FILE ... : the same crop of several pictures, in rows of COLS."""
import sys
import numpy as np
from PIL import Image
out, zoom, place, cols = sys.argv[1], int(sys.argv[2]), sys.argv[3], int(sys.argv[4]); x, y, w = map(int, place.split(":")); t = [np.pad(np.asarray(Image.open(f).convert("L").crop((x, y, x + w, y + w)).resize((w * zoom, w * zoom), Image.BICUBIC)), 3, constant_values=255) for f in sys.argv[5:]]
while len(t) % cols: t.append(np.zeros_like(t[0]))
Image.fromarray(np.vstack([np.hstack(t[i:i + cols]) for i in range(0, len(t), cols)])).save(out)
