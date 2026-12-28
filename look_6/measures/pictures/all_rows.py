"""all_rows.py published | nine OUT.json : every number of the table of the deep slab whose definition was found, picture by picture, into OUT.json, and lowest, highest and mean of each on the screen.
How to run: OMP_NUM_THREADS=1 nice -n 5 /opt/vev/bin/python -B all_rows.py nine ../out/nine.json   (about 2 seconds a picture)
Where each number comes from: deep79.rows (the script of the table); arms_count.row, first column (radial arms); beads.row, twelfth number; star_ranks.row, first and eighth; cam_fit2.middle_of, first; strokes.of_print, sixth and seventh (rank 80); both_pairs.row (recovered), the spread of the deep grey under 0.3 mm."""
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); which, out = sys.argv[1:3]; sys.argv = ["x"]
import numpy as np, warnings; warnings.filterwarnings("ignore")
import deep79, arms_count, scatter, beads, star_ranks, cam_fit2, strokes
from haze_get import get
from pictures import PAIRS
scatter.REF = beads.grey(beads.SPEC["greys"])
class both: pass
src = open("SCRATCH/recovered/cl__both_pairs.py").read(); from PIL import Image; from scipy import ndimage as nd; from lean import middle, CORNER
both = dict(np=np, Image=Image, nd=nd, middle=middle, CORNER=CORNER); exec(src[src.index("def get(p):"): src.index("pairs = {")], both)
def numbers(s, d):
    D = np.asarray(get(d), float); o = {k: float(v) for k, v in deep79.rows(get(d)).items()}
    a = arms_count.row(get(d)); o.update({f"circle {r} um": float(a[i, 0]) for i, r in enumerate(arms_count.RR)})
    b = beads.row(beads.g(d)); o.update({f"goes on for {u} um": float(b[7 + i]) for i, u in enumerate((30, 50, 80, 120, 200))})
    t = star_ranks.row(star_ranks.get(s), star_ranks.get(d)); o.update({"strongest place": float(t[0]), "eighth place": float(t[7])})
    o["likeness to the upper one in the dark middle"] = float(cam_fit2.middle_of(cam_fit2.get(s), cam_fit2.get(d))[0])
    g = strokes.of_print(D); o.update({"grains 80: per mm2": float(g[5]), "grains 80: length over width": float(g[6]), "grains 70: length over width": float(g[1]), "grains 90: length over width": float(g[11])})
    w = both["row"](s, d); o.update({"grey under 0.2 mm": float(w[3]), "grey under 0.3 mm": float(w[7]), "grey under 0.4 mm": float(w[11])}); return o
if __name__ == "__main__":
    R = {}
    for k, (s, d) in PAIRS[which].items(): R[k] = numbers(s, d); print(k, "done", flush=True)
    json.dump(R, open(out, "w"), indent=1); names = list(next(iter(R.values()))); print(f"{which} ({len(R)})".ljust(46), "  lowest  highest     mean | " + " ".join(k[:9].rjust(9) for k in R))
    for n in names: v = np.array([r[n] for r in R.values()]); print(f"{n:46s} {v.min():8.4f} {v.max():8.4f} {v.mean():8.4f} | " + " ".join(f"{x:9.4f}" for x in v))
