"""Greys inside the dark middle and in the ground, as exported and at the greys of the reference."""
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from make_tiles import at_the_greys, grey  # noqa: E402
from texture import PICTURES, REAL  # noqa: E402

reference = grey(str(REAL / "terheyden.png"))
given = [(n, str(p)) for n, (p, b) in PICTURES.items()] + [tuple(g.split("=", 1)) for g in sys.argv[1:]]
print(f"{'':16s}{'zone mm2':>9s}{'mean':>7s}{'sd':>7s}{'=0':>7s}{'p90':>7s} |{'mean*':>7s}{'sd*':>7s}{'<.04*':>7s} | ground {'mean':>6s}{'=0':>7s}{'<20':>7s}{'mean*':>7s}")
for name, path in given:
    raw = grey(path).astype(float)
    at = at_the_greys(grey(path), reference).astype(float)
    dark = ndimage.gaussian_filter(at / 255.0, 5.0) < 0.085
    label, many = ndimage.label(dark)
    if not many:
        print(name, "no zone")
        continue
    area = np.bincount(label.ravel())
    area[0] = 0
    zone = ndimage.binary_erosion(label == area.argmax(), iterations=5)
    broad = ndimage.gaussian_filter(at, 2.0)
    ground = ~ndimage.binary_dilation(label == area.argmax(), iterations=14) & (broad < np.quantile(broad, 0.9))
    z, g = raw[zone], raw[ground]
    print(f"{name:16s}{area.max() * 1e-4:9.3f}{z.mean():7.1f}{z.std():7.1f}{(z < 1).mean():7.2f}{np.quantile(z, 0.9):7.0f} |{at[zone].mean():7.1f}{at[zone].std():7.1f}{(at[zone] < 10).mean():7.2f} |        {g.mean():6.1f}{(g < 1).mean():7.2f}{(g < 20).mean():7.2f}{at[ground].mean():7.1f}")
