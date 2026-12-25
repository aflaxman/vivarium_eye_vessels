"""The grain inside the dark middle of a deep picture (more than 60 um from its rim): autocorrelation at lags of 1 to 5 pixels along rows, columns and the two diagonals, the same after a filter that keeps 25 to 80 um, how even its directions are over 60 and 100 um, and its values (share black, spread over the mean). python ground_dir.py NAME:PATTERN:EYES ..."""
import sys; sys.path[:0]=["/dev/shm/look2","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
import numpy as np
from scipy import ndimage as nd
from haze_get import get, C
from grain_mid import middle
from stars_now import tensor
def ac(z,f,dy,dx):
    a=z[max(0,dy):300+min(0,dy),max(0,dx):300+min(0,dx)]; b=z[max(0,-dy):300+min(0,-dy),max(0,-dx):300+min(0,-dx)]; k=f[max(0,dy):300+min(0,dy),max(0,dx):300+min(0,dx)]&f[max(0,-dy):300+min(0,-dy),max(0,-dx):300+min(0,-dx)]; return np.corrcoef(a[k],b[k])[0,1]
def row(d,least=60):
    d=np.asarray(d,float); m,um=middle(d/255.); f=nd.distance_transform_edt(m)*um>least; o=[]
    for n in range(1,6): o+=[ac(d,f,0,n),ac(d,f,n,0)]
    o+=[ac(d,f,1,1),ac(d,f,1,-1),ac(d,f,2,2),ac(d,f,2,-2)]
    l,t=tensor(d/max(d[f].mean(),1e-9),1.0); c=[]
    for S in (60,100):
        k=S/10/2.35; g=lambda q:nd.gaussian_filter(np.where(f,q,0.),k); a,b,n=g(l*np.cos(2*t)),g(l*np.sin(2*t)),g(l); co=np.hypot(a,b)/np.maximum(n,1e-9); f2=nd.distance_transform_edt(f)*10>S/2; c+=[np.average(co[f2],weights=n[f2]) if f2.sum()>50 else np.nan]
    w=l[f]; c+=[(w*np.cos(2*t[f])).sum()/w.sum()]
    return o+c+[(d[f]<=2).mean(),d[f].std()/d[f].mean(),d[f].mean()/d[~m].mean(),f.sum()*1e-4]
if __name__=="__main__":
    R=[(q,row(get(C+f"/controls_deep/{q}.png"))) for q in ("sacconi","singer","terheyden","zheng")]
    for a in sys.argv[1:]: q,p,e=a.split(":"); R.append((q,list(np.nanmean([row(get(p.replace("*",x))) for x in e.split(",")],0))))
    print("            along rows, across them, lag 1      2             3             4             5         | diagonals 1       2      | evenness 60 100, along rows | black  sd/mean mean/field mm2")
    for q,r in R: print(q.ljust(11)+" ".join(f"{r[2*i]:6.3f} {r[2*i+1]:6.3f}" for i in range(5))+" | "+" ".join(f"{v:6.3f}" for v in r[10:14])+" | "+" ".join(f"{v:6.3f}" for v in r[14:17])+" | "+" ".join(f"{v:5.3f}" for v in r[17:]))
