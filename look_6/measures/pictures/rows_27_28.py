"""rows_27_28.py published | nine : the grains of the dark middle above the 70th, 80th and 90th percentile of its greys, per mm^2 and length over width (strokes.of_print), a line for each picture, then lowest, highest, mean.
How to run: OMP_NUM_THREADS=1 nice -n 5 /opt/vev/bin/python -B rows_27_28.py published"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); which = sys.argv[1]; sys.argv = ["x"]
import numpy as np, warnings; warnings.filterwarnings("ignore")
import strokes
from pictures import PAIRS
print("picture | per mm^2 above the 70th, 80th, 90th percentile | length over width above the 70th, 80th, 90th"); V = []
say = lambda n, v: print(f"{n:12s}", " ".join(f"{x:8.2f}" for x in v[:3]), "|", " ".join(f"{x:7.4f}" for x in v[3:]), flush=True)
for k, (s, d) in PAIRS[which].items(): o = strokes.of_print(np.asarray(strokes.get(d), float)); V.append(o[[0, 5, 10, 1, 6, 11]]); say(k, V[-1])
V = np.array(V)
for n, f in (("lowest", np.min), ("highest", np.max), ("mean", np.mean)): say(n, f(V, 0))
