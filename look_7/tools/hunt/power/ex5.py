"""haze: the share of black pixels and the grey between the lines by place; clumps: the power at long waves by distance; with the superficial picture"""
import numpy as np
from common import *
from scipy import ndimage as ndi
from scipy.stats import skew
out={}
def put(k,v): out.setdefault(k,[]).append(float(v))
y=np.array([h.startswith('made') for h in HALF1])
n=300; inner=np.zeros((n,n),bool); inner[12:-12,12:-12]=True
def cc(u,v): return np.corrcoef(u,v)[0,1]
def loc(x,W,S): return ndi.gaussian_filter(x*W,S)/np.maximum(ndi.gaussian_filter(W,S),1e-3)
for h in HALF1:
    a=load(ROOT+h+'_deep.png'); u=load(ROOT+h+'_upper.png'); d=distance(a); w=inner&(d>10); W=w.astype(float); far=inner&(d>40)
    mean=a[w].mean()
    for S in (5,8,12):
        ok=w&(ndi.gaussian_filter(W,S)>.6)
        mu=loc(a,W,S); sd=np.sqrt(np.maximum(loc(a*a,W,S)-mu*mu,0)); z=loc((a==0).astype(float),W,S); us=ndi.gaussian_filter(u,S)
        dark=loc(np.minimum(a,mean),W,S)
        for nm,o in (('',ok),(' far (>0.4 mm)',ok&far)):
            put('S%d local mean with local sd cc%s'%(S,nm),cc(mu[o],sd[o]))
            put('S%d local mean with black share cc%s'%(S,nm),cc(mu[o],z[o]))
            put('S%d local sd with black share cc%s'%(S,nm),cc(sd[o],z[o]))
            put('S%d sd of black share%s'%(S,nm),z[o].std()); put('S%d black share least 5%%%s'%(S,nm),np.percentile(z[o],5)); put('S%d black share most 5%%%s'%(S,nm),np.percentile(z[o],95))
            put('S%d cv of local mean%s'%(S,nm),mu[o].std()/mu[o].mean()); put('S%d cv of local sd%s'%(S,nm),sd[o].std()/sd[o].mean()); put('S%d cv of local contrast (sd/mean)%s'%(S,nm),(sd/mu)[o].std()/(sd/mu)[o].mean())
            put('S%d skew of local mean%s'%(S,nm),skew(mu[o]))
            put('S%d upper brightness with deep local mean cc%s'%(S,nm),cc(us[o],mu[o])); put('S%d upper brightness with deep local sd cc%s'%(S,nm),cc(us[o],sd[o])); put('S%d upper brightness with deep black share cc%s'%(S,nm),cc(us[o],z[o])); put('S%d upper brightness with deep contrast cc%s'%(S,nm),cc(us[o],(sd/mu)[o]))
    # clumps: long waves by distance
    b1=ndi.gaussian_filter(a*W,3.5)/np.maximum(ndi.gaussian_filter(W,3.5),1e-3); b2=ndi.gaussian_filter(a*W,10)/np.maximum(ndi.gaussian_filter(W,10),1e-3); D=(b1-b2)/mean
    for lo,hi in ((10,25),(25,50),(50,80),(80,200)):
        o=inner&(d>lo)&(d<=hi); put('clumps 0.15-0.4 mm: sd at %.2f-%.2f mm'%(lo/100,hi/100),D[o].std()); put('clumps: skew at %.2f-%.2f mm'%(lo/100,hi/100),skew(D[o])); put('mean grey at %.2f-%.2f mm over mean'%(lo/100,hi/100),a[o].mean()/mean)
for k,v in out.items():
    v=np.array(v); r,m=v[~y],v[y]
    if abs(auc(r,m)-.5)>.2: print('%.3f  %-62s real %8.4f (%.4f) made %8.4f (%.4f)'%(auc(r,m),k,r.mean(),r.std(ddof=1),m.mean(),m.std(ddof=1)))
