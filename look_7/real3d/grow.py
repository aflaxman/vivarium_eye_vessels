"""grow.py TREE OUT EYES [NUMBERS.json] : fields of 3 mm as the data set grows them, from the code of TREE"""
import sys,os,json,pickle,time,warnings; TREE=sys.argv[1]; sys.path[:0]=[TREE+'/src']; warnings.filterwarnings('ignore')
import numpy as np
from multiprocessing import Pool
def one(e):
    from vivarium_eye_vessels.retina import capillaries as C, network
    assert C.__file__.startswith(TREE); f=f"{sys.argv[2]}/pk_{e}.pkl"; t=time.time()
    if os.path.exists(f): return
    s=pickle.load(open(f'/dev/shm/d/states/eye_{e}.pkl','rb')); n=network.vessel_network(s,e); fx,fy=np.clip(.12*np.random.default_rng([13,e]).normal(size=2),-.3,.3)
    num={'side_trees':1,'deep_eyes_differ':1,'halo':1.85,**(json.loads(sys.argv[4]) if len(sys.argv)>4 else {})}
    try:
        with np.errstate(all='ignore'): r=C.network(s,n,(float(fx),float(fy)),3.0,num)
        net=tuple(getattr(r,k) for k in r.__dataclass_fields__) if hasattr(r,'__dataclass_fields__') else tuple(r)
        pickle.dump(net,open(f+'.t','wb')); os.replace(f+'.t',f); print(e,len(net[1]),round(time.time()-t),flush=True)
    except Exception as x: print(e,'FAILED',repr(x)[:500],flush=True)
if __name__=='__main__':
    os.makedirs(sys.argv[2],exist_ok=True)
    with Pool(int(os.environ.get("JOBS","3")),maxtasksperchild=1) as p: p.map(one,[int(e) for e in sys.argv[3].split(',')],chunksize=1)
