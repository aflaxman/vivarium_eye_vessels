"""An experiment, not the package: the same field with the default halo, told the crowns of feet
MORE mm farther from what it saves than downhill.Rule.reads says. Does it then save what the halo
of 2.0 mm saves?

more_feet.py MORE SEED X Y SIDE"""
import pickle
import sys
import time

import fields_of as f
from compare import compare, pieces, told
from part4 import against

from vivarium_eye_vessels.retina import downhill

np = f.np
more, seed, x, y, side = float(sys.argv[1]), int(sys.argv[2]), *map(float, sys.argv[3:6])
reads = downhill.Rule.reads
downhill.Rule.reads = lambda self, cell: reads(self, cell) + more
start = time.time()
with f.Caught() as caught:
    net = f.capillaries.network(*f.eye(seed), (x, y), side, plan=f.plan(seed, 1.5))
name = f.name_of(seed, (x, y), side, 0)[:-3]
narrow, wide = (pickle.load(open(f"{f.OUT}/{name}_h{h}.pkl", "rb")) for h in ("1.5", "2"))
square = narrow["saved"]
print(f"{name}, feet {more} mm farther ({time.time() - start:.0f} s): crowns told beyond the box {len(narrow['beyond']['x'])} nodes before, {len(caught['beyond']['x'])} now")
p, q, r = (pieces(n, square, edge=-1.0) for n in (net, wide["net"], narrow["net"]))
print("  against the halo of 2.0:", told(p, q, compare(p, q)))
print("  against the package with 1.5:", told(p, r, compare(p, r)))
box = narrow["laid_in"]
for tag, bed in (("package", narrow), ("more feet", caught)):
    a, b = bed["raw"][3], wide["raw"][3]
    lines = against(a, b, box, {"lumen": (a["radius"], b["radius"])})
    a, b = bed["drains"], wide["drains"]
    factor = against(a, b, box, {"factor": (a["after"] / a["before"], b["after"] / b["before"])})
    print(f"  {tag}: alone {lines['alone']}, innermost line {lines['innermost'][0]:.3f}, lumen {lines['lumen >1e-9'][1]:.3f}, factor {factor['factor >1e-9'][1]:.3f} mm inside the box (by more than 0.001: {factor['factor >0.001'][1]:.3f})")
