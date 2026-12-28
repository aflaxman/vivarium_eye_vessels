"""height_of_the_mean.py NAME=PICTURE ... : what the heights 90 and 120 of rooted.py are in units of the mean grey: of the picture with its greys brought to Terheyden's, outside its dark middle (150 um and more from it, the field of rooted.py), and by the AWAY rule of greys2."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from scipy import ndimage as nd
from rim_cells import G, REF, at_the_tissue
from greys2 import outside
from outline import middle_of
print("reference: mean outside", round(float(REF[outside(REF)].mean()), 2), "of all", round(float(REF.mean()), 2))
for a in sys.argv[1:]:
    n, f = a.split("=", 1); raw = G(f); p = at_the_tissue(raw, REF).astype(float); m, big, um = middle_of(p); mm = nd.zoom(m.astype(float), 300 / m.shape[0], order=1) > 0.5; away = nd.distance_transform_edt(~mm) * 10.0
    for name, k in (("outside AWAY", outside(raw)), ("150 um and more from the middle", away > 150), ("500 um and more", away > 500)):
        mean = p[k].mean(); print(f"{n:12s} {name:34s} mean {mean:6.2f}   90 = {90 / mean:.3f}   120 = {120 / mean:.3f}   1.4 x mean = {1.4 * mean:.1f}")
