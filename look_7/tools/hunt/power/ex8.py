"""what the skewness at 0.4 mm is: the brightest places of that band, their profile, and a sheet of them; and the crest skewness with one histogram"""
import numpy as np
from common import *
from battery_eq import equal
from scipy import ndimage as ndi
from scipy.stats import skew
from PIL import Image
out={}
def put(k,v): out.setdefault(k,[]).append(float(v))
y=np.array([h.startswith('made') for h in HALF1])
n=300; inner=np.zeros((n,n),bool); inner[15:-15,15:-15]=True; yy,xx=np.mgrid[:n,:n]
tiles={'real':[],'made':[]}
for h in HALF1:
    a=load(ROOT+h+'_deep.png'); d=distance(a); w=inner&(d>12); W=(d>0).astype(float); mean=a[w].mean()
    f=np.where(d>0,a,mean)                                            # the dark middle filled with the mean, so that it makes no edge
    for s1,s2 in ((3,6),(4,8),(6,12),(8,16)):
        D=(ndi.gaussian_filter(f,s1)-ndi.gaussian_filter(f,s2))/mean
        put('DoG %d-%d px: skew'%(s1,s2),skew(D[w])); put('DoG %d-%d px: sd'%(s1,s2),D[w].std()); put('DoG %d-%d px: p99'%(s1,s2),np.percentile(D[w],99)); put('DoG %d-%d px: p1'%(s1,s2),np.percentile(D[w],1))
    D=(ndi.gaussian_filter(f,5)-ndi.gaussian_filter(f,12))/mean
    pk=np.argwhere((D==ndi.maximum_filter(D,25))&w); v=np.array([D[tuple(p)] for p in pk]); pk=pk[np.argsort(-v)][:6]
    prof=[]
    for (cy,cx) in pk:
        r=np.hypot(yy-cy,xx-cx); prof.append([a[(r>=lo)&(r<hi)].mean()/mean for lo,hi in ((0,3),(3,6),(6,10),(10,15),(15,22))])
    prof=np.mean(prof,0)
    for q,nm in zip(prof,('0-30','30-60','60-100','100-150','150-220')): put('six brightest places: mean grey at %s um over the mean'%nm,q)
    if h[-2:] in ('02','05','08','12','15','19','22','24'):
        k=h[:4]; cy,cx=pk[0]; Y=min(max(cy-40,0),220); X=min(max(cx-40,0),220); tiles[k].append(np.kron(a[Y:Y+80,X:X+80],np.ones((4,4))))
    # crests, the greys as they are and with one histogram
    for nm,b in (('raw',a),('eq',equal(a))):
        s=ndi.gaussian_filter(b,1.0); g=ndi.gaussian_filter(b,1.5); Hy,Hx=np.gradient(g); Hrr=np.gradient(Hy,axis=0); Hrc=np.gradient(Hy,axis=1); Hcc=np.gradient(Hx,axis=1)
        th=0.5*np.arctan2(2*Hrc,Hrr-Hcc); e1=Hrr*np.cos(th)**2+2*Hrc*np.cos(th)*np.sin(th)+Hcc*np.sin(th)**2; e2=Hrr+Hcc-e1
        th=np.where(e1<e2,th,th+np.pi/2); ny,nx=np.cos(th),np.sin(th); lam=np.minimum(e1,e2)
        at=lambda im,k,uy,ux: ndi.map_coordinates(im,[yy+k*uy,xx+k*ux],order=1,mode='nearest')
        m0=b[w].mean(); cr=(s>=at(s,1,ny,nx))&(s>at(s,-1,ny,nx))&(lam<0)&w&(s>1.5*m0)
        for k in (2,3):
            z=(b-(at(b,k,-nx,ny)+at(b,-k,-nx,ny))/2)[cr]/m0
            put('%s crest: skew of the second difference along, %d px'%(nm,k),skew(z)); put('%s crest: sd, %d px'%(nm,k),z.std())
        dd=s[cr]/m0; put('%s crest: p99/median (smoothed 1 px)'%nm,np.percentile(dd,99)/np.median(dd))
for k,v in out.items():
    v=np.array(v); r,m=v[~y],v[y]
    print('%.3f  %-68s real %8.4f (%.4f) made %8.4f (%.4f)'%(auc(r,m),k,r.mean(),r.std(ddof=1),m.mean(),m.std(ddof=1)))
S=np.concatenate([np.concatenate([np.pad(t,((0,6),(0,6)),constant_values=128) for t in tiles[k]][i:i+4],1) for k in ('real','made') for i in (0,4)],0)
Image.fromarray((S*1.4).clip(0,255).astype(np.uint8)).save('s6.png'); print(S.shape)
