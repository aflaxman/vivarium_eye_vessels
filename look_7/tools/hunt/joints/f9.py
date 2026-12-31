from base import *
from f1 import prune
RS=np.random.RandomState(5)
def skel(a,t,sg,q,L,flat=12):
    g=nd.gaussian_filter(a,sg) if sg else a; g=g/np.maximum(nd.gaussian_filter(a,flat),4); b=g>np.percentile(g[t],100-q)
    sk=skeletonize(b); sk=prune(sk,L) if L else sk
    lab,n=nd.label(sk,S8); sz=np.bincount(lab.ravel(),minlength=n+1); keep=sz>=6; keep[0]=False; return keep[lab],b
def jn(sk,t):
    c=crossing(sk); j=(c>=3); jl,nj=nd.label(nd.binary_dilation(j,S8)&sk,S8)
    if not nj: return np.zeros(0,int),np.zeros(0,int),(sk&t).sum()*0.0118
    cen=np.array(nd.center_of_mass(j,jl,range(1,nj+1))); y,x=np.round(cen).astype(int).T; k=t[y,x]
    return y[k],x[k],(sk&t).sum()*0.0118
def numbers(p):
    a=load(p); t,d=tissue(a); o={}
    for sg,q in ((0,34),(0.7,34),(1.0,34),(1.5,34),(2.0,34)):
        sk,b=skel(a,t,sg,q,4); y,x,l=jn(sk,t); o[f's{sg}q{q}_joints']=len(y)/l; o[f's{sg}q{q}_len']=l/(t.sum()*1e-4)
    m=middle(a); mi=nd.binary_erosion(m,iterations=6)
    if mi.sum()>1500:
        sk,b=skel(a,mi,0.7,34,4); y,x,l=jn(sk&nd.binary_dilation(mi,iterations=2),mi); o['middle_joints']=len(y)/max(l,.1); o['middle_len']=l/(mi.sum()*1e-4)
    # the same power, random phases (whole picture, flattened)
    f=a/np.maximum(nd.gaussian_filter(a,12),4); f=np.where(t,f,f[t].mean()); F=np.fft.fft2(f-f.mean()); R=np.fft.fft2(RS.randn(*a.shape)); s=np.real(np.fft.ifft2(np.abs(F)*np.exp(1j*np.angle(R))))
    # the histogram of the picture put back
    r=np.argsort(np.argsort(s.ravel())); s=np.sort(f.ravel())[r].reshape(a.shape)*30
    sk,b=skel(s,t,0.7,34,4); y,x,l=jn(sk,t); o['phase_joints']=len(y)/l; o['ratio_to_phase']=o['s0.7q34_joints']/o['phase_joints']
    # kinds of pieces of the skeleton
    for sg in (0.7,1.2):
        sk,b=skel(a,t,sg,34,0); g=nd.gaussian_filter(a,sg); c=crossing(sk); j=c>=3; jd=nd.binary_dilation(j,S8)&sk; seg=sk&~jd&t; lab,n=nd.label(seg,S8); sz=np.bincount(lab.ravel(),minlength=n+1)
        e=np.bincount(lab[(c==1)&seg],minlength=n+1); jl,nj=nd.label(jd,S8); D=nd.grey_dilation(jl,footprint=S8); 
        k=np.zeros(n+1,int); idx=np.nonzero(seg&(D>0)); pr=np.unique(np.c_[lab[idx],D[idx]],axis=0); k=np.bincount(pr[:,0],minlength=n+1)
        br=nd.mean(g,lab,range(n+1)); l=(sk&t).sum()*0.0118; med=np.median(g[sk&t]); ids=np.arange(n+1)>0
        tw=ids&(e>0)&(k==1); li=ids&(k>=2); lo=ids&(k==1)&(e==0); fr=ids&(k==0); P=f'k{sg}_'
        for nm,q_ in (('twig',tw),('link',li),('loop',lo),('free',fr)):
            o[P+nm]=q_.sum()/l
            for a_,b_ in ((0,3),(3,6),(6,10),(10,16),(16,99)): o[P+f'{nm}_{a_}-{b_}']=(q_&(sz>=a_)&(sz<b_)).sum()/l
            o[P+nm+'_dim']=(q_&(br<0.75*med)).sum()/l; o[P+nm+'_bright']=(q_&(br>1.3*med)).sum()/l
        jb=np.array(nd.mean(g,jl,range(1,nj+1))); cy,cx=np.round(np.array(nd.center_of_mass(jd,jl,range(1,nj+1)))).astype(int).T; u=t[cy,cx]
        for lo_,hi_ in ((0,.6),(.6,.8),(.8,1),(1,1.3),(1.3,1.7),(1.7,9)): o[P+f'jbright_{lo_}-{hi_}']=(u&(jb>=lo_*med)&(jb<hi_*med)).sum()/l
    return o
