# same power spectrum and same histogram for all: what is left?
import sys; sys.path.insert(0,'/dev/shm/d/hunt/work_free')
from abl import *
from scipy.special import ndtri
t=time.time()
fy=np.abs(np.fft.fftfreq(300))*300; fx=np.arange(151)
def smoothspec(a):
    p=np.abs(np.fft.rfft2(a-a.mean()))**2
    return ni.gaussian_filter(np.log(p+1),6,mode=('wrap','nearest'))
SP=[smoothspec(a/a.std()*30) for a in A]; mean=np.mean(SP[:len(r)],0)
def equal(a,s): 
    f=np.fft.rfft2((a-a.mean())/a.std()*30); return np.fft.irfft2(f*np.exp((mean-s)/2),a.shape).astype(np.float32)
E=[equal(a,s) for a,s in zip(A,SP)]
RN=[rank(e) for e in E]
V={'equal spectrum':E,'equal spectrum+rank':RN,'equal spec top10':[(e>np.percentile(e,90)).astype(np.float32) for e in E]}
for k,v in V.items():
    for size in (5,9,15):
        X=machine(v,size=size); print(f'{k:22s} size {size} {auc(X):.3f}  {time.time()-t:.0f}s',flush=True)
