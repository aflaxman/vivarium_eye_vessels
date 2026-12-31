"""dark holes between the lines: how big, how many, where; and the isolated points of the dark middle"""
import numpy as np
from common import *
from scipy import ndimage as ndi
from scipy.stats import skew
out={}
def put(k,v): out.setdefault(k,[]).append(float(v))
y=np.array([h.startswith('made') for h in HALF1])
n=300; inner=np.zeros((n,n),bool); inner[12:-12,12:-12]=True
for h in HALF1:
    a=load(ROOT+h+'_deep.png'); d=distance(a); w=inner&(d>12); mean=a[w].mean(); W=(d>0).astype(float)
    for S in (3,4.5,6):
        g=ndi.gaussian_filter(a*W,S)/np.maximum(ndi.gaussian_filter(W,S),1e-3)/mean
        for t in (.5,.6,.7,.8):
            for nm,o in (('all',w),('0.12-0.4 mm',w&(d<40)),('beyond 0.4 mm',w&(d>=40))): put('S%.1f: share of area below %.1f of the mean, %s'%(S,t,nm),(g[o]<t).mean())
    # distance to the nearest bright line pixel: size of the gaps
    s=ndi.gaussian_filter(a,.8); L=s>1.2*mean; dt=ndi.distance_transform_edt(~L)
    for nm,o in (('all',w),('beyond 0.4 mm',w&(d>=40))):
        for q in (90,99,99.9): put('gap: p%s of the distance to a bright line, px, %s'%(q,nm),np.percentile(dt[o],q))
        pk=(dt==ndi.maximum_filter(dt,9))&o
        for t in (4,5,6,8): put('gap: circles of radius > %d px free of bright lines, per mm2, %s'%(t,nm),(pk&(dt>t)).sum()/(o.sum()*1e-4))
    # isolated points in the dark middle
    c=d<-10; mc=a[c].mean(); med=np.median(a[c]); k=np.ones((5,5)); k[1:4,1:4]=0; k/=k.sum(); R=ndi.convolve(a,k)
    mx=(a==ndi.maximum_filter(a,3))&c; A=c.sum()*1e-4
    for t in (3,3.5,4,5): put('middle: points above %.1f means with a ring at 2 px below 1.5 means, per mm2'%t,(mx&(a>t*mc)&(R<1.5*mc)).sum()/A)
    lx=a-ndi.convolve(a,np.array([[.5,0,.5]])); 
    put('middle: skew lx',skew(lx[c])); put('middle: lx p99.5/sd',np.percentile(lx[c],99.5)/lx[c].std()); put('middle: lx p99.5/-p0.5',-np.percentile(lx[c],99.5)/np.percentile(lx[c],.5)); put('middle: lx p99/-p1',-np.percentile(lx[c],99)/np.percentile(lx[c],1)); put('middle: lx p95/-p5',-np.percentile(lx[c],95)/np.percentile(lx[c],5))
    for t in (2,2.5,3,3.5): put('middle: points that stand %.1f means above both neighbours to the left and right, per mm2'%t,((a-np.maximum(np.roll(a,1,1),np.roll(a,-1,1))>t*mc)&c).sum()/A)
for k,v in out.items():
    v=np.array(v); r,m=v[~y],v[y]
    if abs(auc(r,m)-.5)>.15: print('%.3f  %-84s real %8.4f (%.4f) made %8.4f (%.4f)'%(auc(r,m),k,r.mean(),r.std(ddof=1),m.mean(),m.std(ddof=1)))
