"""The marks inside the dark middle: percentiles by the distance to the rim, tails, and whether marks are dots or short threads."""
import sys; sys.path[:0]=["/dev/shm/look2"]
import numpy as np
from scipy import ndimage as nd
from haze_get import get, C
from grain_mid import middle
np.set_printoptions(linewidth=220,suppress=True)
R=((20,60),(60,110),(110,180),(180,280),(280,900))
def row(p):
    d=get(p)/255.; m,um=middle(d); t=nd.distance_transform_edt(m)*um; w=np.percentile(d,99.5); s=nd.gaussian_filter(d,.8); o={}
    ks=[(t>a)&(t<=b) for a,b in R]; e=t>40
    for q in (50,80,90,97,99.5): o[f"p{q}"]=[np.percentile(s[k],q)/w for k in ks]
    o["black"]=[(d[k]<=1/255).mean() for k in ks]
    f=nd.gaussian_filter(d,.8)-nd.gaussian_filter(d,2.0); o["kurt"]=[((f[k]-f[k].mean())**4).mean()/f[k].var()**2 for k in ks]; o["skew"]=[((f[k]-f[k].mean())**3).mean()/f[k].std()**3 for k in ks]
    H=[nd.gaussian_filter(d,1.2,order=x) for x in ((2,0),(1,1),(0,2))]; rt=np.sqrt((H[0]-H[2])**2+4*H[1]**2); r1=np.maximum(-(H[0]+H[2]-rt)/2,0); r2=np.maximum(-(H[0]+H[2]+rt)/2,0); strong=r1>np.percentile(r1[e],85); o["dot over thread at strong marks"]=[(r2[k&strong].mean()/r1[k&strong].mean()) for k in ks]
    lab,n=nd.label((s>np.percentile(s[e],85))&e,np.ones((3,3))); sz=nd.sum(np.ones_like(d),lab,np.arange(1,n+1)); big=sz>=4; L=[]
    for i,sl in enumerate(nd.find_objects(lab),1):
        if sz[i-1]<4: continue
        y,x=np.nonzero(lab[sl]==i); c=np.cov(np.vstack([x,y])*um) if len(y)>2 else None
        if c is None: continue
        v=np.linalg.eigvalsh(c); L.append((4*np.sqrt(max(v[1],0)),4*np.sqrt(max(v[0],0))))
    L=np.array(L); o["marks a mm2, length um: median, 90th, long over wide"]=[n/(e.sum()*um*um/1e6),np.median(L[:,0]),np.percentile(L[:,0],90),np.median(L[:,0]/np.maximum(L[:,1],5))]
    return o
P={n:row(C+f"/controls_deep/{n}.png") for n in ("sacconi","singer","terheyden","zheng")}
G={}
for g in sys.argv[1:]: f,e=g.split(":"); G[f.split("/")[1][:9]]=[row(f.replace("*",x)) for x in e.split(",")]
print("rings inside the rim",R)
for q in P["sacconi"]:
    print(q); [print("   ",n.ljust(10),np.round(r[q],3)) for n,r in P.items()]
    for n,v in G.items(): b=np.array([r[q] for r in v]); print("    "+n.ljust(10),np.round(b.mean(0),3),"sd",np.round(b.std(0,ddof=1),3) if len(b)>1 else "")
