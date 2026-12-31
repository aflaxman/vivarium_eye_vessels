"""made pictures with the copy of the upper layer taken out (fine correlation set to that of the real ones), then one histogram, then traced"""
import sys; sys.path.insert(0,'/dev/shm/d/hunt/work_single')
from cache_eq import *
hp=lambda a: nd.gaussian_filter(a,0.8)-nd.gaussian_filter(a,4.0)
os.makedirs(W+'cache_sub',exist_ok=True)
a,b=int(sys.argv[1]),int(sys.argv[2])
for i in range(a,b+1):
    assert i<=24
    I=load(f'{H}made/{i:02d}_deep.png'); U=load(f'{H}made/{i:02d}_upper.png'); h=hp(U); 
    lo,up=0.,1.
    for _ in range(18):
        m=(lo+up)/2; J=np.clip(I-m*h,0,None); c=np.corrcoef(hp(J).ravel(),h.ravel())[0,1]
        if c>-0.013: lo=m
        else: up=m
    J=eq(J); ln,sk,br,S=lines(J); pickle.dump(dict(lines=ln,sk=sk,br=br,S=S.astype(np.float32),I=J),open(f'{W}cache_sub/made_{i:02d}.pkl','wb')); print(i,round(m,3),end='; ',flush=True)
