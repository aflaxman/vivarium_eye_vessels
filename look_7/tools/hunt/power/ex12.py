"""haze bands: their area in the deep picture, and the wide vessels of the superficial one; clump ratio"""
import numpy as np
from common import *
from scipy import ndimage as ndi
from scipy.stats import skew
out={}
def put(k,v): out.setdefault(k,[]).append(float(v))
y=np.array([h.startswith('made') for h in HALF1])
n=300; inner=np.zeros((n,n),bool); inner[4:-4,4:-4]=True
def loc(x,W,S): return ndi.gaussian_filter(x*W,S)/np.maximum(ndi.gaussian_filter(W,S),1e-3)
for h in HALF1:
    a=load(ROOT+h+'_deep.png'); u=load(ROOT+h+'_upper.png'); d=distance(a); w=inner&(d>12); W=(d>0).astype(float); far=inner&(d>40); mean=a[w].mean()
    for S in (3,4,6):
        z=loc((a==0).astype(float),W,S); mu=loc(a,W,S); sd=np.sqrt(np.maximum(loc(a*a,W,S)-mu**2,0)); c=sd/mu
        for t in (.25,.4,.5): put('haze: share of area where the black share (S%g) is below %.2f of the mean'%(S,t),(z[w]<t*z[w].mean()).mean())
        for t in (.6,.7,.75): put('haze: share of area where the contrast (S%g) is below %.2f of its median'%(S,t),(c[w]<t*np.median(c[w])).mean())
    for S,t in ((2,150),(2,180),(3,130),(3,160),(4,110),(4,130),(4,150),(5,110),(5,130)): put('superficial: share of area with G%g above %d'%(S,t),(ndi.gaussian_filter(u,S)[inner]>t).mean())
    # the thickest superficial vessel: greatest inscribed circle of the bright
    V=ndi.gaussian_filter(u,1)>110; e=ndi.distance_transform_edt(V); put('superficial: greatest half-width, px',e[inner].max()); put('superficial: 99.5th percentile of the half-width',np.percentile(e[inner],99.5))
    f=np.where(d>0,a,mean)
    for s1,s2 in ((5,10),(6,12),(7,14)):
        D=(ndi.gaussian_filter(f,s1)-ndi.gaussian_filter(f,s2))/mean
        for nm,o in (('',inner&(d>12)),(' beyond 0.4 mm',far)): 
            put('DoG %d-%d skew%s'%(s1,s2,nm),skew(D[o])); put('DoG %d-%d p1/p99%s'%(s1,s2,nm),-np.percentile(D[o],1)/np.percentile(D[o],99)); put('DoG %d-%d p5/p95%s'%(s1,s2,nm),-np.percentile(D[o],5)/np.percentile(D[o],95))
    # power of rings of the 2D spectrum outside the middle
    reg=inner&(d>12); T=ndi.gaussian_filter(reg.astype(float),4)*reg; b=(a-(a*T).sum()/T.sum())*T; P=np.abs(np.fft.fft2(b))**2
    q=np.fft.fftfreq(n); FY,FX=np.meshgrid(q,q,indexing='ij'); r=np.hypot(FX,FY); an=np.degrees(np.arctan2(np.abs(FX),np.abs(FY)))
    band=lambda l1,l2,m=1: (P*((r>1/l2)&(r<=1/l1)&m)).sum()/((r>1/l2)&(r<=1/l1)&m).sum()
    for l1,l2 in ((15,40),(17,30),(17,45),(20,35)):
        for m1,m2 in ((6,9.5),(6.5,9)): put('density of power, waves %g-%g px / %g-%g px'%(l1,l2,m1,m2),band(l1,l2)/band(m1,m2)); 
        put('the same without waves within 15 deg of y, %g-%g'%(l1,l2),band(l1,l2,an>15)/band(6.5,9,an>15))
    for t in (8,15,25): put('waves 6-16 px within %d deg of y / the rest'%t,band(6,16,an<t)/band(6,16,an>=t)); put('waves 10-45 px within %d deg of y / the rest'%t,band(10,45,an<t)/band(10,45,an>=t))
for k,v in out.items():
    v=np.array(v); r,m=v[~y],v[y]
    if abs(auc(r,m)-.5)>.18: print('%.3f  %-84s real %8.4f (%.4f) made %8.4f (%.4f)'%(auc(r,m),k,r.mean(),r.std(ddof=1),m.mean(),m.std(ddof=1)))
