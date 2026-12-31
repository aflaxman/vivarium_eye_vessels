import numpy as np
from common import *
from bank import *
from scipy.stats import skew, kurtosis
from scipy import ndimage as ndi
out={}
def put(k,v): out.setdefault(k,[]).append(v)
y=np.array([h.startswith('made') for h in HALF1])
n=300; inner=np.zeros((n,n),bool); inner[12:-12,12:-12]=True
KEEP={}
for h in HALF1:
    a=load(ROOT+h+'_deep.png'); d=distance(a); w=inner&(d>10); c=inner&(d<-15)
    # the plainest fine band: a pixel less the mean of its four neighbours, or of its eight
    k8=np.ones((3,3))/8; k8[1,1]=0; k4=np.array([[0,.25,0],[.25,0,.25],[0,.25,0]])
    l8=a-ndi.convolve(a,k8); l4=a-ndi.convolve(a,k4)
    lx=a-ndi.convolve(a,np.array([[.5,0,.5]])); ly=a-ndi.convolve(a,np.array([[.5],[0],[.5]]))
    for nm,l in (('l8',l8),('l4',l4),('lx',lx),('ly',ly)):
        put(nm+' skew outside',skew(l[w])); put(nm+' skew middle',skew(l[c])); put(nm+' sd/mean outside',l[w].std()/a[w].mean()); put(nm+' p99.5/sd',np.percentile(l[w],99.5)/l[w].std()); put(nm+' p0.5/sd',np.percentile(l[w],.5)/l[w].std())
    g=ndi.gaussian_filter(a,2)
    q=np.percentile(g[w],[25,50,75,90])
    mx=(a==ndi.maximum_filter(a,3))
    for i,(lo,hi) in enumerate(((0,q[0]),(q[0],q[1]),(q[1],q[2]),(q[2],q[3]),(q[3],1e9))):
        ww=w&(g>lo)&(g<=hi)
        put('l8 skew where brightness bin %d'%i,skew(l8[ww])); put('l8 sd bin %d'%i,l8[ww].std()/a[w].mean())
    # local maxima: how many, how high above their ring of radius 2
    ring=np.hypot(*np.mgrid[-3:4,-3:4]); r2=((ring>1.5)&(ring<2.6)).astype(float); r2/=r2.sum()
    R2=ndi.convolve(a,r2)
    pk=mx&w&(a>0)
    put('maxima per mm2',pk.sum()/(w.sum()*1e-4))
    ratio=(a-R2)[pk]/a[w].mean()
    for t in (1,1.5,2,2.5,3): put('maxima higher than their ring by %.1f means, per mm2'%t,(ratio>t).sum()/(w.sum()*1e-4))
    pk2=pk&(a>2*a[w].mean())
    put('of bright maxima ring/peak',np.mean(R2[pk2]/a[pk2]))
    put('bright maxima per mm2',pk2.sum()/(w.sum()*1e-4))
for k,v in out.items():
    v=np.array(v); r,m=v[~y],v[y]
    print('%.3f  %-62s real %8.4f (%.4f) made %8.4f (%.4f)'%(auc(r,m),k,r.mean(),r.std(ddof=1),m.mean(),m.std(ddof=1)))
