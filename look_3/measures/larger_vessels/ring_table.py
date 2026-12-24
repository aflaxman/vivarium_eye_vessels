"""The grain by the distance to the rim, as shares of its own mean: python ring_table.py FOLDER  -> for every variant the median over its eyes"""
import sys, re, numpy as np, warnings; warnings.filterwarnings("ignore")
from pathlib import Path
from scipy import ndimage as ni
sys.path.insert(0,'/dev/shm/look2')
from grain_mid import load, middle
C="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look"
E={"up":((10,40),(40,80),(80,130),(130,200),(200,300)),"deep":((15,60),(60,110),(110,180),(180,280),(280,420),(420,700))}
def row(p,k):
    a=load(p); m,um=middle(a); d=ni.distance_transform_edt(m)*um; w=np.percentile(a,99.5); g=np.median(a[~ni.binary_dilation(m,iterations=int(60/um))])/w
    q=lambda s: np.percentile(a[s],80)/w if s.sum()>300 else np.nan
    e=d>(80 if k=="up" else 110); s=ni.gaussian_filter(a,5/um); gy,gx=ni.sobel(s,0),ni.sobel(s,1)
    return [q((d>lo)&(d<=hi)) for lo,hi in E[k]]+[(gy[e]**2).mean()/((gy[e]**2).mean()+(gx[e]**2).mean())]
if __name__=="__main__":
    f=Path(sys.argv[1]) if len(sys.argv)>1 else None
    show=lambda n,r: print(n.ljust(14)," ".join("  -  " if np.isnan(v) else "%.3f"%v for v in r))
    for k,P in (("up",{"real_1":C+"/look10_reader_kit/real/real_1.png","real_2":C+"/look10_reader_kit/real/real_2.png","terheyden":C+"/controls_19/terheyden.png","zheng":C+"/controls_19/zheng.png","kawai":C+"/controls_19/kawai_panel_a.png"}),("deep",{n:C+"/controls_deep/%s.png"%n for n in ("sacconi","singer","zheng","terheyden")})):
        print(k.upper(),"80th percentile at",E[k],"um from the rim; share of the change down the picture"); R=[row(p,k) for p in P.values()]
        for n,r in zip(P,R): show(n,r)
        show("MEDIAN",np.nanmedian(R,0))
        if not f: continue
        V={}
        for q in sorted(f.glob("*.png")):
            if ".export" in q.name or (("_deep" in q.name)!=(k=="deep")): continue
            V.setdefault(q.stem.replace("_deep","").rsplit("_",1)[0],[]).append(row(q,k))
        for n,r in V.items(): show(n,np.nanmedian(r,0))
