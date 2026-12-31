"""show_pair.py OUT ZOOM X:Y:W UP1|DEEP1|UP2|DEEP2 ... : for each pair of scans of one eye a row: scan 1, scan 2 laid on it, their mean, their difference (grey 128 = no change; same scale for all). For my own eye only."""
import os, sys
sys.path[:0] = ["SCRATCH/tools_real"]
import numpy as np
from PIL import Image
from sn2d import laid
from repeats import warped
out, zoom, place = sys.argv[1], int(sys.argv[2]), sys.argv[3]; x, y, w = map(int, place.split(":")); rows = []
for j in sys.argv[4:]:
    u1, d1, u2, d2, dy, dx, use = laid(j.split("|")); b = warped(d2, dy, dx, 3); c = lambda z: z[y:y + w, x:x + w]; a = d1; m = (a + b) / 2; D = 128 + (a - b) * .8; g = lambda z: np.asarray(Image.fromarray(np.clip(z, 0, 255).astype(np.uint8)).resize((w * zoom, w * zoom), Image.BICUBIC)); rows.append(np.hstack([np.pad(g(c(z)), 3, constant_values=255) for z in (a, b, m, D)]))
Image.fromarray(np.vstack(rows)).save(out)
