"""the same as cache.py on pictures whose greys are forced onto one histogram (mean quantile function of real 1-34)"""
import sys,pickle,os
sys.path.insert(0,'/dev/shm/d/hunt/work_single')
from lines import *
from scipy.stats import rankdata
H='/dev/shm/d/hunt/'; W=H+'work_single/'; Q=np.linspace(0,1,4001)
if not os.path.exists(W+'refq.npy'):
    np.save(W+'refq.npy',np.mean([np.quantile(load(f'{H}real/{i:02d}_deep.png'),Q) for i in range(1,35)],0))
ref=np.load(W+'refq.npy')
def eq(I):
    r=(rankdata(I+1e-3*nd.gaussian_filter(I,1.0)).reshape(I.shape)-0.5)/I.size   # ties of 0 broken by the surroundings
    J=np.interp(r,Q,ref); J[I==0]=np.minimum(J[I==0],J[I==0].mean()); return J
if __name__=='__main__':
    k,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); os.makedirs(W+'cache_eq',exist_ok=True)
    for i in range(a,b+1):
        assert i<=(34 if k=='real' else 24)
        I=eq(load(f'{H}{k}/{i:02d}_deep.png')); ln,sk,br,S=lines(I)
        pickle.dump(dict(lines=ln,sk=sk,br=br,S=S.astype(np.float32),I=I),open(f'{W}cache_eq/{k}_{i:02d}.pkl','wb'))
