"""one_by_one.py NAME=PICTURE ... : the rows of table79.py picture by picture (in place of lowest, highest and middle)"""
import sys
import numpy as np
import table79
from outline import G
R = {}
for g in sys.argv[1:]:
    n, f = g.split("=", 1); R[n] = table79.rows(G(f))
print(" " * 26 + "".join(n[:10].rjust(11) for n in R))
for r in next(iter(R.values())): print(r.ljust(26) + "".join(f"{q[r]:11.4f}" for q in R.values()))
