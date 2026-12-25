"""How far lines go on in the outer field of deep pictures (one distribution of greys): ridges stronger than a level, thinned; per level: mm of ridge a mm2; free ends and junctions a mm of ridge; length of the connected pieces: the length in which half of all ridge lies (um); the longest way within a piece, weighted by length (um); how straight pieces between ends or junctions are (chord over way); and the spread of the brightness along a stroke and between strokes. python strokes.py NAME:PATTERN:EYES ..."""
import sys; T="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles"; sys.path[:0]=[T,"/dev/shm/look2","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
import numpy as np
from scipy import ndimage as nd
from skimage.morphology import thin, remove_small_objects
from haze_get import get, C
from grain_mid import middle
from greys2 import at_the_tissue
REF=np.clip(np.rint(get(C+"/controls_deep/terheyden.png")),0,255).astype(np.uint8)
LEVELS=(.4,.55,.75,1.0)
yy,xx=np.mgrid[:300,:300]; CORNER=(yy<45)&(xx<45); K=np.ones((3,3)); UP=3
def ridges(d,least,s=1.0):
    g=nd.zoom(d,UP,order=3); H=[nd.gaussian_filter(g,s*UP,order=q)*UP*UP for q in ((2,0),(1,1),(0,2))]; l=-(H[0]+H[2]-np.sqrt((H[0]-H[2])**2+4*H[1]**2))/2; return l,thin(l>least)
def way(comp):
    # longest way within a piece: two sweeps over its pixels
    pts=np.argwhere(comp); idx={tuple(p):i for i,p in enumerate(pts)}; from collections import deque
    def sweep(a):
        D=np.full(len(pts),-1.); D[a]=0; Q=deque([a]); last=a
        while Q:
            q=Q.popleft(); y,x=pts[q]
            for dy in (-1,0,1):
                for dx in (-1,0,1):
                    n=idx.get((y+dy,x+dx))
                    if n is not None and D[n]<0: D[n]=D[q]+np.hypot(dy,dx); Q.append(n)
        return int(D.argmax()),float(D.max())
    a,_=sweep(0); b,L=sweep(a); return L
def row(p):
    d=at_the_tissue(np.clip(np.rint(np.asarray(get(p),float)),0,255).astype(np.uint8),REF).astype(float); m,um=middle(d/255.); r=np.where(m,-1.,nd.distance_transform_edt(~m)*um); E=np.minimum.reduce([yy,xx,299-yy,299-xx]); f=(~CORNER)&(r>300)&(E>=8); d=d/d[f].mean(); F=nd.zoom(f.astype(float),UP,order=0)>.5; px=10./UP; A=F.sum()*(px*1e-3)**2; out=[]
    for least in LEVELS:
        l,on=ridges(d,least); on=on&F; n=nd.convolve(on.astype(float),K,mode="constant")-1; n=np.where(on,n,0); L=on.sum()*px*1.12*1e-3; ends=(on&(n==1)).sum(); joint=on&(n>=3); jl,j=nd.label(joint,structure=K); lab,k=nd.label(on,structure=K); size=nd.sum_labels(on,lab,range(1,k+1))*px*1.12; o=np.sort(size)[::-1]; half=o[np.searchsorted(np.cumsum(o),.5*o.sum())]
        boxes=nd.find_objects(lab); big=np.argsort(-size)[:400]; w=[];wl=[]
        for q in big:
            if size[q]<30: continue
            c=lab[boxes[q]]==q+1; w.append(way(c)*px); wl.append(size[q])
        w,wl=np.array(w),np.array(wl); g=d[nd.zoom(f.astype(float),1,order=0)>.5]; out+=[L/A,ends/L,j/L,half,float((w*wl).sum()/wl.sum())]
        # strokes: cut at the junctions; brightness along and between
        cut=on&~nd.binary_dilation(joint,structure=K); s_,ks=nd.label(cut,structure=K); v=nd.zoom(d,UP,order=1)[cut]; t=s_[cut]; cnt=np.bincount(t,minlength=ks+1); mean=np.bincount(t,v,ks+1)/np.maximum(cnt,1); inn=np.sqrt((((v-mean[t])**2).mean())); ok=cnt>=6; bet=np.sqrt(np.average((mean[ok]-np.average(mean[ok],weights=cnt[ok]))**2,weights=cnt[ok])); out+=[inn/v.mean(),bet/v.mean()]
    return out
if __name__=="__main__":
    from concurrent.futures import ProcessPoolExecutor
    J=[(q,[C+f"/controls_deep/{q}.png"]) for q in ("sacconi","singer","terheyden","zheng")]
    for a in sys.argv[1:]: q,p,e=a.split(":"); J.append((q,[p.replace("*",x) for x in e.split(",")]))
    with ProcessPoolExecutor(4) as pool: R=list(pool.map(row,[p for q,P in J for p in P]))
    i=0; V={}
    for q,P in J: V[q]=np.mean(R[i:i+len(P)],0); i+=len(P)
    V["prints"]=np.mean([V[q] for q in ("sacconi","singer","terheyden","zheng")],0)
    for t,h in enumerate(LEVELS):
        print(f"ridges above {h}: mm a mm2 | free ends a mm | junctions a mm | half of all ridge in pieces longer than (um) | longest way, weighted (um) | brightness within a stroke, between strokes")
        for q,v in V.items(): u=v[7*t:7*t+7]; print(f"  {q:10s} {u[0]:5.1f} | {u[1]:5.1f} | {u[2]:5.1f} | {u[3]:5.0f} | {u[4]:5.0f} | {u[5]:.3f} {u[6]:.3f}")
