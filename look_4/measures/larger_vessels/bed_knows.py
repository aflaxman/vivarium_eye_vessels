"""Whether the dim lines about a gathering point know of it: how far the lines run towards the point by distance, apart for the faint, the middling and the bright third of the ridge pixels of a picture, every pixel counted once: python bed_knows.py NAME:PATTERN:EYES ..."""
import sys; sys.path[:0]=["/dev/shm/look2","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
import numpy as np
from scipy import ndimage as nd
from haze_get import get, C
from grain_mid import middle
from stars_now import tensor, score, CORNER, yy, xx
RR=((20,50),(50,80),(80,120),(120,160),(160,220))
def ridges(d,s=1.2):
    l,t=tensor(d,s); n=t+np.pi/2; best=np.ones_like(l,bool)
    for q in (1,-1):
        v=nd.map_coordinates(l,[yy+q*np.sin(n),xx+q*np.cos(n)],order=1,mode="nearest"); best&=l>=v
    return best&(l>0),l,t
def row(d,least=.30,apart=22,flip=None):
    d=np.asarray(d,float); m,um=middle(d/255.); o=nd.distance_transform_edt(~m)*um; E=np.minimum.reduce([yy,xx,299-yy,299-xx]); f=(o>60)&(E>8)&~CORNER; w=d[(o>300)&~CORNER].mean(); d=d/w
    R,l,t=ridges(d); s=score(l*(o>0),t,20,160); s=np.where(f,s,-1); top=(s==nd.maximum_filter(s,apart))&(s>least); y,x=np.nonzero(top); order=np.argsort(-s[y,x])[:12]; y,x=y[order],x[order]
    g=nd.gaussian_filter(d,.7); far=R&(o>150)&(E>6)&~CORNER; q=np.percentile(g[far],(33,67)); out=np.full((3,len(RR)),np.nan)
    acc=[[[] for _ in RR] for _ in range(3)]; num=np.zeros(len(RR)); area=np.zeros(len(RR))
    for y0,x0 in zip(y,x):
        dy,dx=yy-y0,xx-x0; r=np.hypot(dy,dx)*10; th=np.arctan2(dy,dx)
        for j,(a,b) in enumerate(RR):
            k=(r>=a)&(r<b)&(o>0)&~CORNER; area[j]+=k.sum(); kk=k&R; c=np.cos(2*(t[kk]-th[kk])); v=g[kk]; num[j]+=kk.sum()
            for i,h in enumerate((v<q[0],(v>=q[0])&(v<q[1]),v>=q[1])): acc[i][j]+=c[h].tolist()
    return np.array([[np.mean(z) if len(z)>20 else np.nan for z in w] for w in acc]), len(y)
if __name__=="__main__":
    V=[(q,[row(get(C+f"/controls_deep/{q}.png"))]) for q in ("sacconi","singer","terheyden","zheng")]; V.append(("published",[v[0] for _,v in V]))
    for a in sys.argv[1:]: q,p,e=a.split(":"); V.append((q,[row(get(p.replace("*",x))) for x in e.split(",")]))
    print(" "*12+" | ".join(n.ljust(35) for n in ("faint third of the ridges","middling third","bright third"))); print(" "*12+" | ".join(" ".join(f"{a}-{b}".rjust(6) for a,b in RR) for _ in range(3)))
    for q,v in V: z=np.nanmean([r[0] for r in v],0); print(q.ljust(12)+" | ".join(" ".join(f"{u:6.3f}" for u in w) for w in z), " points", round(np.mean([r[1] for r in v]),1))
