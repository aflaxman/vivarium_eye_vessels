"""The surroundings of the dark centre unrolled: along the edge from left to right, away from it from top to bottom.
python unrolled.py OUT.png NAME=PIC ..."""
import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from by_rim import centre
from uneven import at_the_tissue, grey, reference
Z, OUT, IN, W = 6, 30, 5, 1300
ims = []
for g in sys.argv[2:]:
    n, path = g.split("=", 1)
    p = at_the_tissue(grey(path), reference).astype(float)
    m = centre(p); cy, cx = nd.center_of_mass(m)
    phi = np.linspace(0, 2 * np.pi, 721)[:-1]
    r = np.array([max((k for k in np.arange(0, 60, 0.25) if m[int(round(cy + k * np.sin(a))) % 300, int(round(cx + k * np.cos(a))) % 300]), default=0) for a in phi])
    r = nd.gaussian_filter1d(r, 8, mode="wrap")
    x, y = cx + r * np.cos(phi), cy + r * np.sin(phi)
    step = np.hypot(np.diff(np.append(x, x[0])), np.diff(np.append(y, y[0]))); s = np.concatenate([[0], np.cumsum(step)])
    at = np.arange(0, s[-1], 1 / Z)[:W]
    ph = np.interp(at, s, np.append(phi, 2 * np.pi)); rr = np.interp(ph, phi, r, period=2 * np.pi)
    d = np.arange(-IN, OUT, 1 / Z)[:, None]
    q = nd.map_coordinates(p, [cy + (rr + d) * np.sin(ph), cx + (rr + d) * np.cos(ph)], order=3, mode="nearest")
    ims.append((n, np.clip(q, 0, 255).astype(np.uint8)))
h = (IN + OUT) * Z
sheet = Image.new("L", (W, len(ims) * (h + 16)), 70); dr = ImageDraw.Draw(sheet)
for k, (n, q) in enumerate(ims):
    sheet.paste(Image.fromarray(q), (0, k * (h + 16) + 14)); dr.text((4, k * (h + 16) + 1), n, fill=255)
sheet.save(sys.argv[1]); print(sheet.size)
