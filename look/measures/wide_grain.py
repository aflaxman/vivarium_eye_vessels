"""How smooth the wide vessels of a picture are: in the places whose surroundings of 25 um are bright,
the mean grey, its spread, the share of pixels below 60 % of white, and how many pixels there are.

    python wide_grain.py NAME=PICTURE ...
"""
import sys
from pathlib import Path
import numpy as np
from scipy import ndimage
T = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(T))
from greys2 import at_the_tissue  # noqa: E402
from make_tiles import grey  # noqa: E402
from texture import PICTURES  # noqa: E402
reference = grey(str(T.parent / "controls_19" / "terheyden.png"))
def of(raw):
    p = at_the_tissue(raw, reference).astype(float) / 255.0
    out = []
    for sigma, level in ((1.5, 0.70), (2.5, 0.60)):
        m = ndimage.gaussian_filter(p, sigma) > level
        m[:4] = m[-4:] = False; m[:, :4] = m[:, -4:] = False
        v = p[m]
        raw_v = raw[m] / 255.0
        out += [m.mean() * 100, v.mean(), v.std(), (v < 0.6).mean(), raw_v.mean(), raw_v.std()]
    return out
if __name__ == "__main__":
    print(f"{'':16s}" + "".join(f"{h:>9s}" for h in ("area %", "mean", "sd", "<60 %", "raw", "raw sd") * 2))
    for n, (path, _) in PICTURES.items():
        print(f"{n:16s}" + "".join(f"{v:9.3f}" for v in of(grey(str(path)))))
    for g in sys.argv[1:]:
        n, path = g.split("=", 1)
        print(f"{n:16s}" + "".join(f"{v:9.3f}" for v in of(grey(path))))
