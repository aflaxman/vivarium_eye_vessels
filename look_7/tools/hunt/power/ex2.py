import numpy as np
from common import *
from scipy.stats import skew, kurtosis
from scipy import ndimage as ndi
from skimage.feature import hessian_matrix, hessian_matrix_eigvals
out={}
def put(k,v): out.setdefault(k,[]).append(float(v))
y=np.array([h.startswith('made') for h in HALF1])
n=300; inner=np.zeros((n,n),bool); inner[12:-12,12:-12]=True
D={h:(load(ROOT+h+'_deep.png')) for h in HALF1}; DD={h:distance(D[h]) for h in HALF1}
qs=np.linspace(0,100,2001)
ref=np.mean([np.percentile(D[h][inner&(DD[h]>10)],qs)/D[h][inner&(DD[h]>10)].mean() for h in HALF1 if h.startswith('real')],0)
refc=np.mean([np.percentile(D[h][inner&(DD[h]<-15)],qs)/D[h][inner&(DD[h]<-15)].mean() for h in HALF1 if h.startswith('real')],0)
def l8(a): return a-(ndi.uniform_filter(a,3)*9-a)/8
def lx(a): return a-ndi.convolve(a,np.array([[.5,0,.5]]))
def bright_skew(a,w):
    g=ndi.gaussian_filter(a,2); return skew(l8(a)[w&(g>np.percentile(g[w],90))])
rng=np.random.default_rng(0)
for h in HALF1:
    a=D[h]; d=DD[h]; w=inner&(d>10); c=inner&(d<-15); v=a[w]; u=a[c]
    put('middle: skew lx',skew(lx(a)[c]))
    for q in (50,90,99,99.5,99.9): put('middle: p%s/mean'%q,np.percentile(u,q)/u.mean())
    put('middle: sd/mean',u.std()/u.mean()); put('middle: skew',skew(u)); put('middle: kurt',kurtosis(u)); put('middle: zero share',(u==0).mean())
    for t in (3,3.5,4,5): put('middle: points above %.1f means, per mm2'%t,((u>t*u.mean()).sum())/(c.sum()*1e-4))
    for h_ in (1,2,3):
        put('middle: ac x %d'%h_,np.corrcoef(a[:,:-h_][c[:,:-h_]&c[:,h_:]],a[:,h_:][c[:,:-h_]&c[:,h_:]])[0,1]); put('middle: ac y %d'%h_,np.corrcoef(a[:-h_][c[:-h_]&c[h_:]],a[h_:][c[:-h_]&c[h_:]])[0,1])
    # tone made equal to that of the mean real picture
    r=(v+rng.uniform(0,.5,v.size)).argsort().argsort()/(v.size-1)*100
    b=a.copy(); b[w]=np.interp(r,qs,ref)*v.mean(); 
    put('outside: bright-place skew l8',bright_skew(a,w)); put('outside: the same, histogram made equal',bright_skew(b,w))
    r=(u+rng.uniform(0,.5,u.size)).argsort().argsort()/(u.size-1)*100
    b=a.copy(); b[c]=np.interp(r,qs,refc)*u.mean(); put('middle: skew lx, histogram made equal',skew(lx(b)[c]))
    for q in (50,90,95,98,99,99.5,99.9,99.95): put('outside: p%s/mean'%q,np.percentile(v,q)/v.mean())
    put('outside: p99.9/p95',np.percentile(v,99.9)/np.percentile(v,95)); put('outside: max/p99',v.max()/np.percentile(v,99))
    # crest of the bright lines
    s=ndi.gaussian_filter(a,1.0); H=hessian_matrix(a,sigma=1.5,order='rc',use_gaussian_derivatives=False)
    Hrr,Hrc,Hcc=H; ev=hessian_matrix_eigvals(H); lam=ev[1]                       # the most negative
    th=0.5*np.arctan2(2*Hrc,Hrr-Hcc)                                             # one axis, (r,c) = (cos,sin)
    e1=Hrr*np.cos(th)**2+2*Hrc*np.cos(th)*np.sin(th)+Hcc*np.sin(th)**2; e2=Hrr+Hcc-e1
    th=np.where(e1<e2,th,th+np.pi/2)                                             # the axis across the line
    yy,xx=np.mgrid[:n,:n]; ny,nx=np.cos(th),np.sin(th)
    f1=ndi.map_coordinates(s,[yy+ny,xx+nx],order=1,mode='nearest'); f2=ndi.map_coordinates(s,[yy-ny,xx-nx],order=1,mode='nearest')
    crest=(s>=f1)&(s>f2)&(lam<0)&w&(s>1.5*v.mean())
    # along the line: the crest against its own neighbours 3 px before and behind
    ty,tx=-nx,ny
    def at(img,k): return ndi.map_coordinates(img,[yy+k*ty,xx+k*tx],order=1,mode='nearest')
    for k in (2,3,4):
        A1,A2=at(a,k),at(a,-k)
        q=(a/np.maximum((A1+A2)/2,5))[crest]
        put('crest: a / mean of both sides %d px along, p95'%k,np.percentile(q,95)); 
        z=(a-(A1+A2)/2)[crest]/v.mean(); put('crest: sd of second difference along, %d px'%k,z.std()); put('crest: skew of second difference along, %d px'%k,skew(z))
    S5=np.stack([at(s,k) for k in range(-6,7)]); m5=S5.mean(0); sd5=S5.std(0)
    put('crest: cv along 12 px',(sd5/m5)[crest].mean())
    put('crest: median grey/mean',np.median(a[crest])/v.mean()); put('crest: p95/median',np.percentile(a[crest],95)/np.median(a[crest])); put('crest: p99/median',np.percentile(a[crest],99)/np.median(a[crest])); put('crest: px per mm2',crest.sum()/(w.sum()*1e-4))
for k,v in out.items():
    v=np.array(v); r,m=v[~y],v[y]
    print('%.3f  %-62s real %8.4f (%.4f) made %8.4f (%.4f)'%(auc(r,m),k,r.mean(),r.std(ddof=1),m.mean(),m.std(ddof=1)))
