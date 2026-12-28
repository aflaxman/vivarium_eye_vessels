"""kawai_rows.py [CUT ...] : the rows of table79.py for the cuts of kawai_cuts.py, each brought to 300 x 300 pixels (bicubic), in memory alone; the two last lines: the axis of the wide vessels (core.py) when the picture has the greys of the reference before (greys2.py), which core.py itself does not do"""
import sys
import numpy as np
import kawai_cuts, table79
from core import core
from rim_cells import REF, at_the_tissue
N = sys.argv[1:] or list(kawai_cuts.CUTS); R = {}
for n in N:
    p = kawai_cuts.at_300(kawai_cuts.CUTS[n]()); R[n] = table79.rows(p); k = core(at_the_tissue(p, REF)); R[n]["axis 26-36, greys brought"], R[n]["white axis, greys brought"] = k[1], k[4]; print("done", n, file=sys.stderr, flush=True)
print(" " * 26 + "".join(n[:15].rjust(16) for n in R))
for r in next(iter(R.values())): print(r.ljust(26) + "".join(f"{q[r]:16.4f}" for q in R.values()))
