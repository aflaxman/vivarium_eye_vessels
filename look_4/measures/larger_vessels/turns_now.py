"""How much the lines of a deep picture turn, near the rim (0 to 300 um) and farther out (400 um and more): for the runs of 80 um and more the turn of the way over 40, 60 and 100 um (degrees, median and 80th percentile), the share of runs of 100 um and more that are nearly straight, and how much the brightness goes up and down along a run. python turns_now.py NAME:PATTERN:EYES ..."""
import sys; sys.path[:0]=["/dev/shm/look2","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
import numpy as np
from scipy import ndimage as nd
from skimage.morphology import thin
from haze_get import get, C
from grain_mid import middle
yy,xx=np.mgrid[:300,:300]; CORNER=(yy<45)&(xx<45)
def ways(d,level=70,up=3):
    d=np.asarray(d,float); m,um=middle(d/255.); r=np.where(m,-1.,nd.distance_transform_edt(~m)*um); E=np.minimum.reduce([yy,xx,299-yy,299-xx]); f=(~CORNER)&(r>400)&(E>=6); w=d[f].mean(); g=nd.gaussian_filter(d,.8)/w
    big=nd.zoom(d,up,order=3); H=[nd.gaussian_filter(big,1.0*up,order=q) for q in ((2,0),(1,1),(0,2))]; l=-(H[0]+H[2]-np.sqrt((H[0]-H[2])**2+4*H[1]**2))/2; F=nd.zoom(f.astype(float),up,order=0)>.5; on=thin(l>np.percentile(l[F],level)); n=nd.convolve(on.astype(int),np.ones((3,3)),mode="constant")*on; seg=on&(n<=3); lab,c=nd.label(seg,np.ones((3,3))); out=[]
    P=[[] for _ in range(c+1)]
    for y,x in zip(*np.nonzero(seg)): P[lab[y,x]].append((y,x))
    for q in P[1:]:
        if len(q)*10/up<70: continue
        S=set(q); ends=[p for p in q if sum((p[0]+a,p[1]+b) in S for a in(-1,0,1) for b in(-1,0,1))==2]
        if not ends: continue
        way=[ends[0]]; S.discard(ends[0])
        while True:
            y,x=way[-1]; nx=[(y+a,x+b) for a,b in((0,1),(1,0),(0,-1),(-1,0),(1,1),(1,-1),(-1,1),(-1,-1)) if (y+a,x+b) in S]
            if not nx: break
            way.append(nx[0]); [S.discard(p) for p in nx]
        w_=np.array(way,float)/up; s=nd.gaussian_filter1d(w_,1.0*up,axis=0,mode="nearest"); L=np.r_[0,np.cumsum(np.hypot(*np.diff(s,axis=0).T))]*10
        if L[-1]<80: continue
        t=np.arange(0,L[-1],10.); a=np.c_[np.interp(t,L,s[:,0]),np.interp(t,L,s[:,1])]; mid=a.mean(0).astype(int); b=nd.map_coordinates(g,a.T,order=1); out.append((r[tuple(np.clip(mid,0,299))],min(E[tuple(np.clip(mid,0,299))],99),CORNER[tuple(np.clip(mid,0,299))],a*10,b))
    return out
def row(d):
    W=[w for w in ways(d) if w[1]>=6 and not w[2]]; out=[]
    for lo,hi in ((0,300),(400,2000)):
        Q=[w for w in W if lo<w[0]<=hi]; o=[]
        for gap in (4,6,10):
            T=[]
            for w in Q:
                a=w[3]
                if len(a)>gap: v1=a[gap//2:-gap//2 or None]-a[:-gap][:len(a[gap//2:-gap//2 or None])] if False else a[gap//2:len(a)-gap//2]-a[:len(a)-gap]; v2=a[gap:]-a[gap//2:len(a)-gap//2]; c=np.arctan2(v1[:,0]*v2[:,1]-v1[:,1]*v2[:,0],(v1*v2).sum(1)); T+=list(np.degrees(np.abs(c)))
            o+=[np.median(T),np.percentile(T,80)]
        long=[w for w in Q if (len(w[3])-1)*10>=100]; st=[np.hypot(*(w[3][-1]-w[3][0]))/((len(w[3])-1)*10) for w in long]; o+=[np.mean(np.array(st)>.97),len(long)/max(len(Q),1)]
        o+=[np.mean([w[4].std()/w[4].mean() for w in Q]),np.mean([np.abs(np.diff(w[4][::3])).mean()/w[4].mean() for w in Q])]; out+=o
    return out
if __name__=="__main__":
    R=[(q,row(get(C+f"/controls_deep/{q}.png"))) for q in ("sacconi","singer","terheyden","zheng")]; R+=[("mean",list(np.mean([r for _,r in R],0)))]
    for a in sys.argv[1:]: q,p,e=a.split(":"); v=[row(get(p.replace("*",x))) for x in e.split(",")]; R.append((q,list(np.mean(v,0))))
    for j,t in enumerate(("0 to 300 um from the rim","400 um and more")):
        print(t+"\n            turn over 40 um: med 80% | 60 um     | 100 um     | straight, long | bright cv, step over 30 um")
        for q,r in R: r=r[10*j:10*j+10]; print(q.ljust(18)+f"{r[0]:6.1f} {r[1]:6.1f} | {r[2]:5.1f} {r[3]:5.1f} | {r[4]:5.1f} {r[5]:5.1f} | {r[6]:.3f} {r[7]:.3f} | {r[8]:.3f} {r[9]:.3f}")
