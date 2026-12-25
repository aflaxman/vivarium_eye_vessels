"""Is there a faint copy of the superficial picture in the deep one of the same scan: python copy_now.py NAME:DEEP_PATTERN:UPPER_PATTERN:EYES ...
(a) correlation of the two, both less their mean over 60 um, outside the dark middle, at no shift and, for chance, at 16 shifts of 80 to 250 um (mean, spread); (b) the same of the deep picture where it is dim (below its median) alone; (c) share of the deep picture below .15 of its mean by the level of the upper one there; (d) its median there"""
import sys; sys.path[:0]=["/dev/shm/look2"]
import numpy as np
from scipy import ndimage as nd
from haze_get import get, C
from grain_mid import middle
from stars_now import CORNER, xx, yy
Q=(0,.15,.4,.8,1.3,2.0,3.0,9.)
def high(a,f): w=nd.gaussian_filter(f.astype(float),3.); return a-nd.gaussian_filter(a*f,3.)/np.maximum(w,1e-6)
def row(d,u):
    d,u=np.asarray(d,float),np.asarray(u,float); m,um=middle(d/255.); o=nd.distance_transform_edt(~m)*um; E=np.minimum.reduce([yy,xx,299-yy,299-xx]); f=(o>150)&~CORNER&(E>26); g=nd.gaussian_filter(d,.8); g/=g[f].mean(); v=nd.gaussian_filter(u,.8); v/=v[f].mean(); G,V=high(g,(o>0)&~CORNER),high(v,~CORNER)
    def corr(k,dy,dx): a=G[k]; b=np.roll(V,(dy,dx),(0,1))[k]; return np.corrcoef(a,b)[0,1]
    rng=np.random.default_rng(1); S=[(int(round(r*np.sin(t))),int(round(r*np.cos(t)))) for r,t in zip(rng.uniform(8,25,16),np.arange(16)*np.pi/8)]; low=f&(g<np.median(g[f])); out=[]
    for k in (f,low): s=[corr(k,*q) for q in S]; out+=[corr(k,0,0),np.mean(s),np.std(s)]
    for a,b in zip(Q[:-1],Q[1:]): k=f&(v>=a)&(v<b); out+=[(g[k]<.15).mean() if k.sum()>60 else np.nan, np.median(g[k]) if k.sum()>60 else np.nan, k.sum()/f.sum()]
    return out
if __name__=="__main__":
    U={"sacconi":C+"/look10_reader_kit/real/real_1.png","singer":C+"/look10_reader_kit/real/real_2.png","terheyden":C+"/controls_19/terheyden.png","zheng":C+"/controls_19/zheng.png"}
    V=[(q,[row(get(C+f"/controls_deep/{q}.png"),get(U[q]))]) for q in U]; V.append(("published",[r for _,v in V for r in v]))
    for a in sys.argv[1:]: q,p,s,e=a.split(":"); V.append((q,[row(get(p.replace("*",x)),get(s.replace("*",x))) for x in e.split(",")]))
    print("            correlation: here, by chance (sd) | where the deep one is dim: here, by chance (sd)"); [print(q.ljust(12)+" ".join(f"{z:7.3f}" for z in np.nanmean(v,0)[:3])+"   | "+" ".join(f"{z:7.3f}" for z in np.nanmean(v,0)[3:6])) for q,v in V]
    print("share of the deep picture below .15, by the level of the upper one "+" ".join(f"{a}-{b}" for a,b in zip(Q[:-1],Q[1:]))); [print(q.ljust(12)+" ".join(f"{z:7.3f}" for z in np.nanmean(v,0)[6::3])) for q,v in V]
    print("median of the deep picture there"); [print(q.ljust(12)+" ".join(f"{z:7.3f}" for z in np.nanmean(v,0)[7::3])) for q,v in V]
    print("share of the field"); [print(q.ljust(12)+" ".join(f"{z:7.3f}" for z in np.nanmean(v,0)[8::3])) for q,v in V]
