"""from a line to the next line beside it: how far, how even"""
import numpy as np
from common import *
from scipy import ndimage as ndi
out={}
def put(k,v): out.setdefault(k,[]).append(float(v))
y=np.array([h.startswith('made') for h in HALF1])
n=300; inner=np.zeros((n,n),bool); inner[4:-4,4:-4]=True; yy,xx=np.mgrid[:n,:n]
def crest(a,thr=1.2):
    s=ndi.gaussian_filter(a,1.0); Hrr=ndi.gaussian_filter(a,1.5,order=(2,0)); Hcc=ndi.gaussian_filter(a,1.5,order=(0,2)); Hrc=ndi.gaussian_filter(a,1.5,order=(1,1))
    th=0.5*np.arctan2(2*Hrc,Hrr-Hcc); e1=Hrr*np.cos(th)**2+2*Hrc*np.cos(th)*np.sin(th)+Hcc*np.sin(th)**2; e2=Hrr+Hcc-e1
    th=np.where(e1<e2,th,th+np.pi/2); ny,nx=np.cos(th),np.sin(th)
    at=lambda im,k: ndi.map_coordinates(im,[yy+k*ny,xx+k*nx],order=1,mode='nearest')
    return (s>=at(s,1))&(s>at(s,-1))&(np.minimum(e1,e2)<0)&(s>thr),ny,nx,s
def gaps(c,ny,nx,o,L=20):
    """distance across the line from every crest pixel in o to the next crest, each side; L where none is met"""
    i,j=np.nonzero(c&o); C=ndi.binary_dilation(c,iterations=0) if False else c
    fat=ndi.binary_dilation(c,np.ones((2,2)))
    r=[]
    for sg in (1,-1):
        g=np.full(i.size,float(L))
        for k in np.arange(L,2.4,-.5):
            Y=np.clip(np.rint(i+sg*k*ny[i,j]).astype(int),0,n-1); X=np.clip(np.rint(j+sg*k*nx[i,j]).astype(int),0,n-1)
            g[c[Y,X]]=k
        r.append(g)
    return np.array(r)
# test: lines along y, 7 px apart
t=np.zeros((300,300)); t[:,10::7]=100; t=ndi.gaussian_filter(t,1); c,ny,nx,_=crest(t/t.mean(),.5); print('drawn 7 px apart, found',np.median(gaps(c,ny,nx,inner&(xx>30)&(xx<270))))
for h in HALF1:
    a=load(ROOT+h+'_deep.png'); d=distance(a); o=inner&(d>25)&(xx>20)&(xx<279)&(yy>20)&(yy<279); a=a/a[inner&(d>12)].mean()
    for thr in (1.2,2.0):
        c,ny,nx,s=crest(a,thr); g=gaps(c,ny,nx,o); G=g.ravel()
        T='lines above %.1f: '%thr
        put(T+'gap mean',G.mean()); put(T+'gap sd/mean',G.std()/G.mean()); put(T+'share of gaps below 4 px',(G<4).mean()); put(T+'share of gaps 5-9 px',((G>=5)&(G<=9)).mean()); put(T+'share of gaps above 12 px',(G>12).mean())
        put(T+'gap p90/p50',np.percentile(G,90)/np.percentile(G,50)); put(T+'the two sides go together: cc',np.corrcoef(np.minimum(g[0],15),np.minimum(g[1],15))[0,1]); put(T+'both sides 5-9 px',((g>=5)&(g<=9)).all(0).mean()); put(T+'both sides above 9 px',(g>9).all(0).mean()); put(T+'crest px per mm2',c[o].mean()*1e4)
    dt=ndi.distance_transform_edt(~c0) if False else None
for k,v in out.items():
    v=np.array(v); r_,m=v[~y],v[y]
    print('%.3f  %-60s real %8.4f (%.4f) made %8.4f (%.4f)'%(auc(r_,m),k,r_.mean(),r_.std(ddof=1),m.mean(),m.std(ddof=1)))
