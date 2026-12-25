"""How far lines keep one direction: over pairs of ridge pixels of a picture the mean of cos 2(angle between the two lines), by their distance (um) and by where the second lies as seen from the first: along its line (within 30 degrees), askew or across it (within 30 degrees of the normal): python parallel.py up|deep NAME=PATTERN ..."""
import sys, glob; sys.path[:0]=["/dev/shm/look2"]
import numpy as np
from scipy import ndimage as nd
from haze_where import get
from haze_fit import pairs
from stars_now import tensor, yy, xx, middle, CORNER
D=[(30,60),(60,90),(90,130),(130,180),(180,250),(250,350),(350,500)]
def row(d,seed=1,n=2600):
    d=np.asarray(d,float); m,um=middle(d/255.); o=nd.distance_transform_edt(~m)*um; f=(o>120)&(np.minimum.reduce([yy,xx,299-yy,299-xx])>=6)&~CORNER; g=d/d[f].mean(); l,t=tensor(g); s=nd.gaussian_filter(g,.8); vx,vy=-np.sin(t),np.cos(t); up=nd.map_coordinates(s,[yy+vy,xx+vx],order=1); dn=nd.map_coordinates(s,[yy-vy,xx-vx],order=1); R=f&(s>=up)&(s>dn)&(l>np.median(l[f])); y,x=np.nonzero(R); r=np.random.default_rng(seed); i=r.permutation(len(y))[:n]; y,x=y[i],x[i]; T=t[y,x]; dy,dx=y[:,None]-y[None],x[:,None]-x[None]; q=np.hypot(dy,dx)*10; way=np.arctan2(-dy,-dx); a=np.abs(np.cos(way-T[:,None])); c=np.cos(2*(T[:,None]-T[None])); o=[]
    for w in (a>.866,(a<=.866)&(a>=.5),a<.5): o.append([c[w&(q>=p)&(q<z)].mean() for p,z in D])
    near=[(w&(q>=30)&(q<60)).sum()/len(y) for w in (a>.866,a<.5)]
    return np.r_[np.ravel(o),near,len(np.nonzero(R)[0])/ (f.sum()*1e-4)/100]
if __name__=="__main__":
    k=1 if sys.argv[1]=="deep" else 0; V={n:[row(get(p[k]))] for n,p in pairs.items()}; V["published"]=[v[0] for v in V.values()]
    for a in sys.argv[2:]: n,p=a.split("="); V[n]=[row(get(f)) for f in sorted(glob.glob(p))]
    for j,h in enumerate(("along","askew","across")):
        print(h.ljust(11)," ".join(f"{p}-{z}".rjust(7) for p,z in D))
        for n,v in V.items(): z=np.array(v)[:,7*j:7*j+7]; print("  "+n.ljust(10)," ".join(f"{x:7.3f}" for x in z.mean(0)),("  sd "+" ".join(f"{x:.3f}" for x in z.std(0,ddof=1))) if len(v)>1 else "")
    for n,v in V.items(): print(n.ljust(10),"neighbours at 30-60 um along, across",np.round(np.mean(v,0)[-3:-1],2),"ridge pixels a mm2 /100",round(np.mean(v,0)[-1],2))
