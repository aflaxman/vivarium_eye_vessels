import sys,json,pickle; sys.path[:0]=["/dev/shm/look2"]
import numpy as np, cam_lab2, grain_deep
from haze_fit import pairs
from PIL import Image
V=json.load(open(sys.argv[1])); K=[pickle.load(open(f"/dev/shm/look2/{sys.argv[3]}/{e}.pkl","rb")) for e in sys.argv[2].split(",")]
f=lambda v:" ".join(f"{x:.3f}" for x in v[:6])+" | "+" ".join(f"{x:.3f}" for x in v[6:12])
def r(a): Image.fromarray(np.uint8(np.clip(a,0,255))).save("/dev/shm/look2/tmp_gf.png"); return grain_deep.row("/dev/shm/look2/tmp_gf.png")
P=[grain_deep.row(p[1]) for p in pairs.values()]; print("mean by um inside the rim | fine structure"); print("published".ljust(22),f(np.mean(P,0))); print("   sd".ljust(22),f(np.std(P,0,ddof=1)))
for n,c in V.items(): c={k:tuple(x) if isinstance(x,list) else x for k,x in c.items()}; print(n.ljust(22),f(np.nanmean([r(cam_lab2.shown(k,**c)[1]) for k in K],0)))
