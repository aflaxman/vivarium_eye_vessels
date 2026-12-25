"""The finest shares of the spectrum of deep pictures under rules of cam_lab2: python fine_try.py RULES.json EYES LAB"""
import sys, json, pickle; sys.path[:0]=["/dev/shm/look2"]
import numpy as np, cam_lab2, psd
from haze_fit import pairs
from haze_where import get
V=json.load(open(sys.argv[1])); eyes=sys.argv[2].split(","); K=[pickle.load(open(f"/dev/shm/look2/{sys.argv[3]}/{e}.pkl","rb")) for e in eyes]
print("field 20-23 23-27 27-32 32-38 | 56-70 70-90 || middle 20-23 23-27 27-32 32-38 | 56-70 70-90 || field 23-32 along rows, columns | middle the same")
def line(z): f,m=100*z[0],100*z[1]; return " ".join(f"{x:5.2f}" for x in f[0,:4])+" | "+" ".join(f"{x:5.2f}" for x in f[0,6:8])+" || "+" ".join(f"{x:5.2f}" for x in m[0,:4])+" | "+" ".join(f"{x:5.2f}" for x in m[0,6:8])+" || "+f"{f[1,1:3].sum():5.2f} {f[2,1:3].sum():5.2f} | {m[1,1:3].sum():5.2f} {m[2,1:3].sum():5.2f}"
print("published".ljust(14),line(np.mean([psd.row(get(p[1])) for p in pairs.values()],0)))
for n,c in V.items(): c={k:tuple(x) if isinstance(x,list) else x for k,x in c.items()}; ex=c.pop("export",0); print(n.ljust(14),line(np.mean([psd.row(cam_lab2.shown(k,**c)[1]) for k in K],0)),flush=True)
