"""Greys of the tissue as exported: share of pure black, quantiles, share of pure white."""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from greys2 import outside  # noqa: E402
from make_tiles import grey  # noqa: E402
from texture import PICTURES  # noqa: E402

given = [("print " + n, str(p)) for n, (p, _) in PICTURES.items()] + [tuple(g.split("=", 1)) for g in sys.argv[1:]]
print(f"{'':20s}{'<=2':>6s}{'<=8':>6s}" + "".join(f"{'q' + str(q):>6s}" for q in (10, 25, 40, 50, 60, 75, 90, 95)) + f"{'>=250':>7s}{'mean':>6s}")
for name, path in given:
    raw = grey(path)
    v = raw[outside(raw)]
    print(f"{name:20s}{(v <= 2).mean():6.2f}{(v <= 8).mean():6.2f}" + "".join(f"{np.percentile(v, q):6.0f}" for q in (10, 25, 40, 50, 60, 75, 90, 95)) + f"{(v >= 250).mean():7.3f}{v.mean():6.0f}")
