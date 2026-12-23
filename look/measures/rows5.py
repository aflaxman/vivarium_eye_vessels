"""Rows of chosen groups of numbers5, real prints and given pictures side by side."""
import json, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parent / "probe")]
from make_tiles import grey
from uneven import reference
from numbers5 import THREAD, LINES, ROWS, WAYS, newest, targets5
from texture import PICTURES
mean, sd, groups = targets5()
names = {"thread": THREAD, "lines": LINES, "rows": ROWS, "ways": WAYS}
pics = {n: (grey(str(PICTURES[n][0])), PICTURES[n][1]) for n in ("sacconi", "singer", "terheyden", "zheng")}
for g in sys.argv[1:]:
    n, p = g.split("=", 1); pics[n] = (grey(p), None)
v = {n: newest(p, b) for n, (p, b) in pics.items()}
for g, labels in names.items():
    print(g.ljust(16) + "".join(n[:7].rjust(9) for n in pics))
    for k, l in enumerate(labels):
        print(("  " + l).ljust(16) + "".join(f"{v[n][g][k]:9.3f}" for n in pics))
