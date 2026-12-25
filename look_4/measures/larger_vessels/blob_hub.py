"""How near the hazy blobs of a deep picture lie to its gathering places: median distance (um) of the 8 highest maxima of the local floor to the nearest of the 10 strongest stars, for the picture and for 400 random places, and the mean floor within 60, 60 to 120 and 120 to 200 um of a star over that of the field: python blob_hub.py NAME:PREFIX:EYES"""
import sys; sys.path[:0]=["/dev/shm/look2"]
import numpy as np, warnings
warnings.filterwarnings("ignore")
from scipy import ndimage as nd
from haze_where import maps, get, C, yy, xx, CORNER
from stars_now import tensor, score
src=open("/dev/shm/look2/blobs.py").read(); tops_src=src[src.index("def tops"):src.index("def row")]; exec(tops_src)
S=C+"/controls_19/"; R=C+"/look10_reader_kit/real/"
pairs={"sacconi":(R+"real_1.png",C+"/controls_deep/sacconi.png"),"singer":(R+"real_2.png",C+"/controls_deep/singer.png"),"terheyden":(S+"terheyden.png",C+"/controls_deep/terheyden.png"),"zheng":(S+"zheng.png",C+"/controls_deep/zheng.png")}
def row(s,d,rng=np.random.default_rng(1)):
    f,r,cm,c,m,fl,Z=maps(s,d); f=f&(np.minimum.reduce([yy,xx,299-yy,299-xx])>=12); g=np.asarray(d,float); g=g/g[f].mean(); l,t=tensor(g); st=score(l,t,20,160); y,x=tops(fl,f,8,25); a,b=tops(np.where(f,st,-9),f,10,35); D=lambda y,x: 10*np.min(np.hypot(y[:,None]-a[None],x[:,None]-b[None]),1); ys,xs=np.nonzero(f); i=rng.integers(len(ys),size=400); near=10*np.min(np.hypot(yy[...,None]-a,xx[...,None]-b),2)
    return [np.median(D(y,x)),np.median(D(ys[i],xs[i])),(D(y,x)<100).mean(),(D(ys[i],xs[i])<100).mean(),*(fl[f&(near>=p)&(near<q)].mean()/fl[f].mean() for p,q in ((0,40),(40,80),(80,120),(120,200)))]
fam={n:[p] for n,p in pairs.items()}; fam["published"]=list(pairs.values())
for a in sys.argv[1:]: n,p,e=a.split(":"); fam[n]=[(p.replace("*",x)+".png",p.replace("*",x)+"_deep.png") for x in e.split(",")]
print("distance of blobs to a star, of any place; share within 100 um, of any place | floor over the field's at 0-40 40-80 80-120 120-200 um from a star")
for n,ps in fam.items(): v=np.mean([row(get(a),get(b)) for a,b in ps],0); print(f"{n:11s}"+" ".join(f"{x:7.2f}" for x in v[:4])+" | "+" ".join(f"{x:6.3f}" for x in v[4:]))
