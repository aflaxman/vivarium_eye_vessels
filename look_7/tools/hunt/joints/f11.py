from base import *
from f1 import prune
from f9 import skel
def info(sk,t,g):
    """pieces of a skeleton: list of (pixels, joints that it touches, free ends, mean grey, direction of the chord, label); joints: centre"""
    c=crossing(sk); j=c>=3; jd=nd.binary_dilation(j,S8)&sk; seg=sk&~jd; lab,n=nd.label(seg,S8); sz=np.bincount(lab.ravel(),minlength=n+1); e=np.bincount(lab[(c==1)&seg],minlength=n+1)
    jl,nj=nd.label(jd,S8); D=nd.grey_dilation(jl,footprint=S8); q=np.nonzero(seg&(D>0)); pr=np.unique(np.c_[lab[q],D[q]],axis=0); k=np.bincount(pr[:,0],minlength=n+1) if len(pr) else np.zeros(n+1,int)
    return c,j,jd,lab,n,sz,e,jl,nj,pr,k,nd.mean(g,lab,range(n+1))
def numbers(p):
    a=load(p); t,d=tissue(a); o={}; A=t.sum()*1e-4
    for sg in (0.7,1.0,1.4):
        g=nd.gaussian_filter(a,sg)
        for L in (0,4,6):
            sk,b=skel(a,t,sg,34,L); comp,m=nd.label(sk,S8); csz=np.bincount(comp.ravel(),minlength=m+1); c=crossing(sk); hasj=np.bincount(comp[c>=3],minlength=m+1)>0
            inside=nd.minimum(t.astype(int),comp,range(m+1))>0; l=(sk&t).sum()*0.0118; P=f's{sg}L{L}_'
            fr=(~hasj)&inside; fr[0]=False
            for lo in (12,16,20,25): o[P+f'alone{lo}_mm2']=(fr&(csz>=lo)).sum()/A
            o[P+'alone16_share']=csz[fr&(csz>=16)].sum()/csz[1:].sum(); o[P+'alone_share']=csz[fr].sum()/csz[1:].sum()
            nj=nd.label(nd.binary_dilation(c>=3,S8)&sk&t,S8)[1]; o[P+'jpm']=nj/l
            big=np.sort(csz[1:])[::-1]; o[P+'longest5_share']=big[:5].sum()/big.sum()
            # net or tree: cycles for each joint
            ncomp=m; 
    sk,b=skel(a,t,1.0,34,4); g=nd.gaussian_filter(a,1.0); c,j,jd,lab,n,sz,e,jl,nj,pr,k,br=info(sk,t,g); l=(sk&t).sum()*0.0118; med=np.median(g[sk&t])
    for lo,hi in ((0,3),(3,6),(6,10),(10,16),(16,99)):
        for nm,q in (('link',(k>=2)),('twig',(k==1)&(e>0)),('alone',k==0)):
            o[f'z_{nm}{lo}-{hi}']=(q&(sz>=max(lo,1))&(sz<hi)).sum()/l
    return o
