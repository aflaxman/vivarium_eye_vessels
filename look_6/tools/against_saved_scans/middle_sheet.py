"""middle_sheet.py OUT.png SIDE_PX TIMES PICTURE ... : the square round the centre of the deep dark middle of each picture, enlarged without smoothing; six to a row. Never leaves the machine if a real scan is in it."""
import sys, warnings; warnings.filterwarnings("ignore")
S = "SCRATCH"; sys.path[:0] = [S + "/tools_real"]
import numpy as np, scipy.ndimage as nd
from PIL import Image
from shape import ridges, middle_of, UP
side, times = int(sys.argv[2]), int(sys.argv[3]); tiles = []
for path in sys.argv[4:]:
    a = np.asarray(Image.open(path).convert("L")); f = nd.zoom(a.astype(float), UP, order=3, mode="nearest"); k, t = ridges(nd.gaussian_filter(f, 0.6)); dark = middle_of(k)
    r, c = (int(v / UP) for v in nd.center_of_mass(dark)); r, c = (min(max(v, side // 2), a.shape[0] - side // 2) for v in (r, c)); p = a[r - side // 2 : r + side // 2, c - side // 2 : c + side // 2]; tiles.append(np.pad(np.kron(p, np.ones((times, times), np.uint8)), 6, constant_values=128))
while len(tiles) % 6: tiles.append(np.full_like(tiles[0], 128))
Image.fromarray(np.vstack([np.hstack(tiles[i : i + 6]) for i in range(0, len(tiles), 6)])).save(sys.argv[1])
