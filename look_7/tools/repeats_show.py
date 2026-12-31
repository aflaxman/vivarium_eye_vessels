"""repeats_show.py OUT.png ZOOM X Y W UP1|DEEP1|UP2|DEEP2 ... : for every pair a row: the first deep scan, the second laid on it, their mean, their difference (grey = the same), all with one scale of greys a row. Pictures of real scans stay on the machine."""
import sys
sys.path[:0] = ["SCRATCH/tools_real"]
import numpy as np
from PIL import Image
from repeats import load, registered, warped

out, zoom, X, Y, W = sys.argv[1], int(sys.argv[2]), *map(int, sys.argv[3:6]); rows = []
for arg in sys.argv[6:]:
    u1, d1, u2, d2 = map(load, arg.split("|")); dy, dx, inside, said = registered(u1, d1, u2, d2); b = warped(d2, dy, dx); g = np.median(d1[inside]) / np.median(b[inside]); b = b * g; top = np.quantile(d1, .997); c = lambda q: np.clip(q[Y:Y + W, X:X + W] / top * 255, 0, 255); diff = np.clip(128 + (d1 - b)[Y:Y + W, X:X + W] / top * 255 * .8, 0, 255)
    rows.append(np.concatenate([np.pad(z, 2, constant_values=255) for z in (c(d1), c(b), c((d1 + b) / 2), diff)], 1)); print(said)
z = np.concatenate(rows, 0).astype(np.uint8); Image.fromarray(z).resize((z.shape[1] * zoom, z.shape[0] * zoom), Image.BICUBIC).save(out)
