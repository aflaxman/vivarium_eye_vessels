"""How patchy the grain of the dark middle is: the coefficient of variation of its local strength (squares under bells of 40, 70 and 120 um), and the same for its mean: python patchy_grain.py RULES.json EYES LAB"""
import sys, json, pickle; sys.path[:0]=["/dev/shm/look2"]
import numpy as np, cam_lab2
from scipy import ndimage as nd
from haze_fit import pairs
from haze_where import get
from stars_now import middle
def row(d):
    d=np.asarray(d,float); m,um=middle(d/255.); r=nd.distance_transform_edt(m)*um; w=r>100; b=d-nd.gaussian_filter(d,4.); o=[]
    for s in (4.,7.,12.):
        k=nd.gaussian_filter(w.astype(float),s); e=nd.gaussian_filter(np.where(w,b**2,0.),s)/np.maximum(k,1e-3); g=nd.gaussian_filter(np.where(w,d,0.),s)/np.maximum(k,1e-3); q=w&(k>.6); o+=[np.sqrt(e)[q].std()/np.sqrt(e)[q].mean(),g[q].std()/g[q].mean()]
    return np.array(o)
P=np.array([row(get(p[1])) for p in pairs.values()]); print("strength, mean at 40 um | 70 um | 120 um"); [print(n.ljust(14)," ".join(f"{x:.3f}" for x in v)) for n,v in zip([*pairs,"published"],[*P,P.mean(0)])]
V=json.load(open(sys.argv[1])); K=[pickle.load(open(f"/dev/shm/look2/{sys.argv[3]}/{e}.pkl","rb")) for e in sys.argv[2].split(",")]
for n,c in V.items(): c={k:tuple(x) if isinstance(x,list) else x for k,x in c.items()}; Q=np.array([row(cam_lab2.shown(k,**c)[1]) for k in K]); print(n.ljust(14)," ".join(f"{x:.3f}" for x in Q.mean(0)),"  sd"," ".join(f"{x:.3f}" for x in Q.std(0,ddof=1)))
