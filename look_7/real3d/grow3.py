"""grow3.py OUT EYES '{capillary numbers}' : fields of 3 mm with IN_DEPTH and changes to it, from S/wt"""
import sys,os,json,pickle,time,warnings; sys.path[:0]=['SCRATCH/wt/src']; warnings.filterwarnings('ignore')
import numpy as np
from multiprocessing import Pool
def one(e):
    from vivarium_eye_vessels.retina import capillaries as C, network, plexus, wiring
    from vivarium_eye_vessels.octa.depth_scan import IN_DEPTH
    f=f"{sys.argv[1]}/pk_{e}.pkl"; t=time.time()
    if os.path.exists(f): return
    try:
        s=plexus.run(e); n=network.vessel_network(s,e); fx,fy=np.clip(.12*np.random.default_rng([13,e]).normal(size=2),-.3,.3)
        L=wiring.eye_layers(s,n,IN_DEPTH['layers'],{'side_trees':1})
        with np.errstate(all='ignore'): r=C.network(s,n,(float(fx),float(fy)),3.0,{'side_trees':1,**IN_DEPTH['capillaries'],**json.loads(sys.argv[3])},layers=L)
        pickle.dump(tuple(r),open(f+'.t','wb')); os.replace(f+'.t',f); print(e,len(r[1]),round(time.time()-t),flush=True)
    except Exception as x: print(e,'FAILED',repr(x)[:500],flush=True)
if __name__=='__main__':
    os.makedirs(sys.argv[1],exist_ok=True)
    with Pool(int(os.environ.get("JOBS","3")),maxtasksperchild=1) as p: p.map(one,[int(e) for e in sys.argv[2].split(',')],chunksize=1)
