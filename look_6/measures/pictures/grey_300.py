"""grey_300.py published | nine : the unevenness of the grey of the tissue 0.15 mm and more outside the rim under a Gaussian of 0.2, 0.3 and 0.4 mm: its standard deviation over its mean (the fourth number of both_pairs.row for each width; that script was recovered from the session, SCRATCH/recovered/cl__both_pairs.py, and is read here unchanged, but for its paths).
How to run: OMP_NUM_THREADS=1 nice -n 5 /opt/vev/bin/python -B grey_300.py published"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); which = sys.argv[1]
import numpy as np, warnings; warnings.filterwarnings("ignore")
src = open("SCRATCH/recovered/cl__both_pairs.py").read(); a, b = src.index("def get(p):"), src.index("pairs = {")
sys.argv = ["x"]
from PIL import Image
from scipy import ndimage as nd
from lean import middle, CORNER
exec(src[a:b])
from pictures import PAIRS
print("picture | under 0.2, 0.3, 0.4 mm"); V = []
say = lambda n, v: print(f"{n:12s}", " ".join(f"{x:.4f}" for x in v), flush=True)
for k, (s, d) in PAIRS[which].items(): o = row(s, d); V.append([o[3], o[7], o[11]]); say(k, V[-1])
V = np.array(V)
for n, f in (("lowest", np.min), ("highest", np.max), ("mean", np.mean)): say(n, f(V, 0))
