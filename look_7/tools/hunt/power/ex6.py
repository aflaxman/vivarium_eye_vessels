"""the deep picture beneath the wide bright vessels of the superficial one, against its own surroundings"""
import numpy as np
from common import *
from scipy import ndimage as ndi
out={}
def put(k,v): out.setdefault(k,[]).append(float(v))
y=np.array([h.startswith('made') for h in HALF1])
n=300; inner=np.zeros((n,n),bool); inner[12:-12,12:-12]=True
for h in HALF1:
    a=load(ROOT+h+'_deep.png'); u=load(ROOT+h+'_upper.png'); d=distance(a); w=inner&(d>15)
    mean=a[w].mean()
    for nm,S,q in (('wide',4,96),('middle-sized',2.5,96)):
        us=ndi.gaussian_filter(u,S); V=(us>np.percentile(us[inner&(d>15)],q))
        lab,k=ndi.label(V); sz=ndi.sum(V,lab,np.arange(1,k+1)); V=np.isin(lab,1+np.flatnonzero(sz>150))
        dv=ndi.distance_transform_edt(~V)
        on=w&V; ring=w&(dv>12)&(dv<=30)
        if on.sum()<300: 
            put(nm+': found',0); 
            for k_ in ('mean','black share','p25','p50','p75','p95','sd','contrast'): put(nm+': '+k_+' on/ring',np.nan)
            continue
        put(nm+': found',1)
        A,B=a[on],a[ring]
        put(nm+': mean on/ring',A.mean()/B.mean()); put(nm+': black share on/ring',(A==0).mean()/(B==0).mean())
        for p in (25,50,75,95): put(nm+': p%d on/ring'%p,(np.percentile(A,p)+1)/(np.percentile(B,p)+1))
        put(nm+': sd on/ring',A.std()/B.std()); put(nm+': contrast on/ring',(A.std()/A.mean())/(B.std()/B.mean()))
        prof=[a[w&(dv>=lo)&(dv<hi)].mean()/mean for lo,hi in ((0,.5),(.5,3),(3,6),(6,10),(10,16),(16,30))]
        for (lo,hi),p in zip(((0,.5),(.5,3),(3,6),(6,10),(10,16),(16,30)),prof): put(nm+': mean by distance %g-%g px'%(lo,hi),p)
    # the superficial brightness as a whole, taken in quarters
    us=ndi.gaussian_filter(u,3); o=inner&(d>40); Q=np.percentile(us[o],[25,50,75,90])
    for i,(lo,hi) in enumerate(((-1,Q[0]),(Q[0],Q[1]),(Q[1],Q[2]),(Q[2],Q[3]),(Q[3],1e9))):
        s=o&(us>lo)&(us<=hi); put('superficial brightness class %d: deep mean'%i,a[s].mean()/a[o].mean()); put('superficial brightness class %d: deep black share'%i,(a[s]==0).mean()/(a[o]==0).mean()); put('superficial brightness class %d: deep contrast'%i,(a[s].std()/a[s].mean())/(a[o].std()/a[o].mean()))
for k,v in out.items():
    v=np.array(v); r,m=v[~y],v[y]; r=r[np.isfinite(r)]; m=m[np.isfinite(m)]
    print('%.3f  %-62s real %8.4f (%.4f) made %8.4f (%.4f)'%(auc(r,m),k,r.mean(),r.std(ddof=1),m.mean(),m.std(ddof=1)))
