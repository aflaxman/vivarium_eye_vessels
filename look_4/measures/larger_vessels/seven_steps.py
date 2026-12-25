"""The 97th and the 90th percentile of the deep picture over its mean by seven steps of the brightness of the superficial one, over its 99.5th percentile: python seven_steps.py NAME:PREFIX:EYES"""
import sys; sys.path[:0]=["/dev/shm/look2"]
import numpy as np
from scipy import ndimage as nd
from haze_where import get, C, middle, yy, xx, CORNER
S=C+"/controls_19/"; R=C+"/look10_reader_kit/real/"
fam={"published":[(R+"real_1.png",C+"/controls_deep/sacconi.png"),(R+"real_2.png",C+"/controls_deep/singer.png"),(S+"terheyden.png",C+"/controls_deep/terheyden.png"),(S+"zheng.png",C+"/controls_deep/zheng.png")]}
for a in sys.argv[1:]: n,p,e=a.split(":"); fam[n]=[(p.replace("*",x)+".png",p.replace("*",x)+"_deep.png") for x in e.split(",")]
K=(0,.05,.15,.3,.45,.6,.8,9)
def row(s,d):
    d=np.asarray(d,float); s=np.asarray(s,float); m,um=middle(d/255.); r=nd.distance_transform_edt(~m)*um; E=np.minimum.reduce([yy,xx,299-yy,299-xx]); f=(~CORNER)&(~m)&(r>150)&(E>=6); g=d/d[f].mean(); t=s/np.percentile(s[f],99.5)
    return [np.percentile(g[f&(t>=a)&(t<b)],q) for q in (97,90,40) for a,b in zip(K[:-1],K[1:])]
for n,ps in fam.items():
    V=np.array([row(get(a),get(b)) for a,b in ps]); v=V.mean(0); print(f"{n:10s}"+" | ".join(" ".join(f"{x:5.2f}" for x in v[i:i+7]) for i in (0,7,14)))
    if n=="published": [print(f"  {k:8s}"+" | ".join(" ".join(f"{x:5.2f}" for x in w[i:i+7]) for i in (0,7,14))) for k,w in zip(("sacconi","singer","terheyd","zheng"),V)]
