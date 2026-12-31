from base import *
from f1 import prune
def one(a,t,sg,q,L,mn=6):
    g=nd.gaussian_filter(a,sg); g=g/np.maximum(nd.gaussian_filter(a,12),4); b=g>np.percentile(g[t],100-q)
    sk=skeletonize(b); sk=prune(sk,L) if L else sk
    lab,n=nd.label(sk,S8); sz=np.bincount(lab.ravel(),minlength=n+1); keep=sz>=mn; keep[0]=False; sk=keep[lab]
    c=crossing(sk); j=(c>=3); jl,nj=nd.label(nd.binary_dilation(j,S8)&sk,S8)
    cen=np.array(nd.center_of_mass(j,jl,range(1,nj+1))) if nj else np.zeros((0,2)); y,x=np.round(cen).astype(int).T
    k=t[y,x]; return sk,y[k],x[k],(sk&t).sum()*0.0118
def numbers(p):
    a=load(p); t,d=tissue(a); o={}
    for sg in (0.5,0.7,0.9):
        for q in (24,28,32,36):
            for L in (0,4,7):
                sk,y,x,l=one(a,t,sg,q,L); o[f's{sg}q{q}L{L}_joints']=len(y)/l
                if L==4: 
                    dd=d[y,x]; S=sk&t
                    for nm,lo,hi in (('near',0,30),('mid',30,70),('far',70,999)): o[f's{sg}q{q}L{L}_joints_{nm}']=((dd>=lo)&(dd<hi)).sum()/((S&(d>=lo)&(d<hi)).sum()*0.0118)
                    for nm,lo,hi in (('top',0,100),('low',200,300)): 
                        w=np.zeros_like(t); w[lo:hi]=True; o[f's{sg}q{q}L{L}_joints_{nm}']=((y>=lo)&(y<hi)).sum()/((S&w).sum()*0.0118)
    return o
