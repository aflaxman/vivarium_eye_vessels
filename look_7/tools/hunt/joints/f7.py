from base import *
from f1 import prune
def numbers(p):
    a=load(p); t,d=tissue(a); o={}; A=t.sum()*PX*PX
    for sg in (0.6,1.0,1.5):
        g=nd.gaussian_filter(a,sg); g=g/np.maximum(nd.gaussian_filter(a,12),4); gt=np.where(t,g,-1)
        for q in (20,30,35,40,45,50,55,60):
            th=np.percentile(g[t],100-q); b=(g>th)&t; dk=(~b)&t
            lb,nb=nd.label(b,S8); sb=np.bincount(lb.ravel())[1:]; ld,ndk=nd.label(dk); sd=np.bincount(ld.ravel())[1:]
            # dark pieces which do not touch the outline of the tissue
            rim=np.unique(ld[(nd.binary_dilation(~t))&dk]); ok=np.ones(ndk+1,bool); ok[0]=False; ok[rim]=False; s=np.r_[0,sd][ok]
            P=f's{sg}q{q}_'
            o[P+'dark_closed']=s.sum()/dk.sum(); o[P+'cells']=len(s)/A; o[P+'cells_ge4']=(s>=4).sum()/A; o[P+'cells_ge12']=(s>=12).sum()/A
            o[P+'darkbig']=sd.max()/dk.sum(); o[P+'brightpieces']=nb/A; o[P+'brightbig']=sb.max()/b.sum()
            o[P+'euler']=(nb-len(s))/A
    return o
