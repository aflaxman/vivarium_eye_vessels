"""is the unevenness at 0.17-0.3 mm in where the lines lie or in how bright they are"""
import numpy as np
from common import *
from battery_eq import equal
from scipy import ndimage as ndi
out={}
def put(k,v): out.setdefault(k,[]).append(float(v))
y=np.array([h.startswith('made') for h in HALF1])
n=300; inner=np.zeros((n,n),bool); inner[4:-4,4:-4]=True; yy,xx=np.mgrid[:n,:n]
q=np.fft.fftfreq(n); FY,FX=np.meshgrid(q,q,indexing='ij'); r=np.hypot(FX,FY)
def ratio(b,reg,l=(17,30,6.5,9)):
    T=ndi.gaussian_filter(reg.astype(float),4)*reg; b=(b-(b*T).sum()/T.sum())*T; P=np.abs(np.fft.fft2(b))**2
    band=lambda l1,l2: P[(r>1/l2)&(r<=1/l1)].mean()
    return band(l[0],l[1])/band(l[2],l[3]), band(l[0],l[1])/(T**2).sum()
def loc(x,W,S): return ndi.gaussian_filter(x*W,S)/np.maximum(ndi.gaussian_filter(W,S),1e-3)
for h in HALF1:
    a=load(ROOT+h+'_deep.png'); d=distance(a); reg=inner&(d>12); far=inner&(d>40); mean=a[reg].mean(); a=a/mean
    for nm,o in (('',reg),(' beyond 0.4 mm',far)):
        put('grey: ratio%s'%nm,ratio(a,o)[0]); 
        s=ndi.gaussian_filter(a,1.0); Hrr=ndi.gaussian_filter(a,1.5,order=(2,0)); Hcc=ndi.gaussian_filter(a,1.5,order=(0,2)); Hrc=ndi.gaussian_filter(a,1.5,order=(1,1))
        th=0.5*np.arctan2(2*Hrc,Hrr-Hcc); e1=Hrr*np.cos(th)**2+2*Hrc*np.cos(th)*np.sin(th)+Hcc*np.sin(th)**2; e2=Hrr+Hcc-e1
        th=np.where(e1<e2,th,th+np.pi/2); ny,nx=np.cos(th),np.sin(th)
        at=lambda im,k: ndi.map_coordinates(im,[yy+k*ny,xx+k*nx],order=1,mode='nearest')
        cr=((s>=at(s,1))&(s>at(s,-1))&(np.minimum(e1,e2)<0)&(s>1.2)).astype(float)
        put('lines only (1 on a crest, 0 beside): ratio%s'%nm,ratio(cr,o)[0]); put('lines only: power at 170-300 um / mean density%s'%nm,ratio(cr,o)[1]/cr[o].mean())
        # brightness of the crests in a window, of its own
        W=cr*o; m5=ndi.gaussian_filter(s*W,5)/np.maximum(ndi.gaussian_filter(W,5),1e-3); m12=ndi.gaussian_filter(s*W,12)/np.maximum(ndi.gaussian_filter(W,12),1e-3)
        put('brightness of the crests: sd of its local mean (5 px less 12 px)%s'%nm,((m5-m12)/m12)[o&(ndi.gaussian_filter(W,5)>.02)].std())
        den=ndi.gaussian_filter(W,5)/np.maximum(ndi.gaussian_filter(o.astype(float),5),1e-3); den2=ndi.gaussian_filter(W,12)/np.maximum(ndi.gaussian_filter(o.astype(float),12),1e-3)
        put('crest length in a window: sd (5 px less 12 px) over mean%s'%nm,((den-den2)/den2)[o].std())
        put('crest px per mm2%s'%nm,cr[o].mean()*1e4)
        c=np.corrcoef((m5-m12)[o&(ndi.gaussian_filter(W,5)>.02)],(den-den2)[o&(ndi.gaussian_filter(W,5)>.02)])[0,1]; put('crest length and brightness go together: cc%s'%nm,c)
for k,v in out.items():
    v=np.array(v); r_,m=v[~y],v[y]
    print('%.3f  %-84s real %8.4f (%.4f) made %8.4f (%.4f)'%(auc(r_,m),k,r_.mean(),r_.std(ddof=1),m.mean(),m.std(ddof=1)))
