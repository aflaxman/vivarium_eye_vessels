# the candidate numbers in one place
import sys; sys.path.insert(0,'/dev/shm/d/hunt/work_free')
from load import *
from faz import middle, dist
from prof import ridges, hess
from scipy import ndimage as ni
from scipy.stats import rankdata
from skimage.morphology import skeletonize
s8=np.ones((3,3),int)
def ghost(a,u,d):
    R,th,st=ridges(u,1.5); R=R&(d>.1); R[:8]=R[-8:]=False; R[:,:8]=R[:,-8:]=False; i,j=np.nonzero(R); t=th[i,j]; nx,ny=-np.sin(t),np.cos(t)
    f=lambda q: np.mean([ni.map_coordinates(a,[i+s*q*ny,j+s*q*nx],order=1).mean() for s in (1,-1)])
    return f(0)/f(4)
def cells(a,d,q=65):
    o=d>.1; B=a>np.percentile(a[o],q); H,n=ni.label(~B); ha=np.bincount(H.ravel())[1:]; c=np.array(ni.maximum(d,H,range(1,n+1))); return ((ha>=4)&(ha<100)&(c>.1)).sum()/(o.sum()*1e-4)
def joints(a,d,q=75):
    o=d>.1; B=a>np.percentile(a[o],q); S=skeletonize(B); nb=ni.convolve(S.astype(np.int16),np.ones((3,3),np.int16),mode='constant')*S-S
    J=ni.label((nb>=3)&S&o,s8)[1]; L=((S[:,1:]&S[:,:-1]&o[:,1:]).sum()+(S[1:]&S[:-1]&o[1:]).sum()+1.41421*((S[1:,1:]&S[:-1,:-1]&~S[1:,:-1]&~S[:-1,1:]&o[1:,1:]).sum()+(S[1:,:-1]&S[:-1,1:]&~S[1:,1:]&~S[:-1,:-1]&o[1:,1:]).sum()))*.01
    return J/L
def bands(a,d):
    f=np.abs(np.fft.rfft2(a-a.mean()))**2; fr=np.hypot(np.fft.fftfreq(300,.01)[:,None],np.fft.rfftfreq(300,.01)[None]); g=lambda lo,hi: f[(fr>=lo)&(fr<hi)].sum()
    return g(4,6)/g(11,15)
def along(a,d,sg=1.5):
    l1,l2,t=hess(a,sg); w=np.maximum(-l1,0)**2; K=d>.1; return (np.cos(2*t)*w)[K].sum()/w[K].sum()
def couple(a,d,s=6):
    o=(d>.15).astype(float); w=np.maximum(ni.gaussian_filter(o,s),1e-6); mu=ni.gaussian_filter(a*o,s)/w; sd=np.sqrt(np.maximum(ni.gaussian_filter(a*a*o,s)/w-mu*mu,0)); K=d>.15; return np.corrcoef(mu[K],sd[K])[0,1]
def haze(a,d,n=9):
    o=d>.15; f=lambda z: ni.uniform_filter(z.astype(np.float64),n); mu=f(a); sd=np.sqrt(np.maximum(f(a.astype(float)**2)-mu*mu,0)); return ((mu>.9*np.median(mu[o]))&(sd<.75*np.median(sd[o]))&o).sum()/o.sum()
def dark(a,d,n=13):
    o=d>.15; mu=ni.uniform_filter(a.astype(np.float64),n); return ((mu<.7*np.median(mu[o]))&o).sum()/o.sum()
def ringsd(a,d,n=7):
    mu=ni.uniform_filter(a.astype(np.float64),n); sd=np.sqrt(np.maximum(ni.uniform_filter(a.astype(float)**2,n)-mu*mu,0)); return sd[(d>.2)&(d<=.6)].mean()/sd[d>.6].mean()
def border(a,d): return np.mean([a[0].mean()/a[5:25].mean(),a[-1].mean()/a[-25:-5].mean(),a[:,0].mean()/a[:,5:25].mean(),a[:,-1].mean()/a[:,-25:-5].mean()])
ALL=dict(cells=cells,joints=joints,bands=bands,along=along,couple=couple,haze=haze,dark=dark,ringsd=ringsd,border=border)
