"""make.py EYES : flat volumes (share of the way ILM to EZ) of simulated scans with and without echoes, their labels and the wide vessels."""
import sys,os; S='SCRATCH'; sys.path.insert(0,S+'/wt/src')
import pickle,numpy as np
from multiprocessing import get_context
def one(e):
    from vivarium_eye_vessels.octa import truth,depth_scan; from vivarium_eye_vessels.octa.surfaces import from_layer_grid
    os.makedirs(S+'/t3c/data3',exist_ok=True); f=f'{S}/t3c/data3/{e}.npz'
    if os.path.exists(f): return
    n,s,meta,L=pickle.load(open(f'{S}/t3c/eyes/pk_{e}.pkl','rb'))[:4]; A=truth.volume(n,s,meta,L,(0.,0.),2.4,456); o,st=A['origin_mm'],A['step_mm']
    ny,nx,nz=228,456,A['vessel'].shape[0]; yy=o[1]+st[1]*2*np.arange(ny); xx=o[2]+st[2]*np.arange(nx); X,Y=np.meshgrid(xx,yy); ez=from_layer_grid(L).boundary('EZ',X,Y); out={}
    def flat(v,nearest=False):
        v=np.moveaxis(v[:,::2],0,2); g=np.empty((ny,nx,110),v.dtype if nearest else np.float32)
        for k,u in enumerate((np.arange(-10,100)+.5)/100):
            z=np.clip((u*ez/1000-o[0])/st[0],0,nz-2)
            if nearest: g[...,k]=np.take_along_axis(v,np.rint(z).astype(int)[...,None],2)[...,0]; continue
            i=z.astype(int); w=z-i; g[...,k]=np.take_along_axis(v,i[...,None],2)[...,0]*(1-w)+np.take_along_axis(v,(i+1)[...,None],2)[...,0]*w
        return g
    print('volume um below the surface',round(1000*o[0]),round(1000*(o[0]+st[0]*nz)),'step',1000*st[0],'zone',np.quantile(ez,[0,.5,1]).round())
    for arm,p in (('Z',{}),): out[arm]=np.log(np.maximum(flat(depth_scan.scan(A,L,int(e),p)['flow'].astype(np.float32)),1e-2)).astype(np.float16)
    np.savez(f+'.t.npz',y=flat(A['vessel'].astype(np.uint8),True),kind=flat(A['kind'].astype(np.uint8),True),r=np.hypot(X,Y).astype(np.float32),**out); os.replace(f+'.t.npz',f); print(e,flush=True)
if __name__=='__main__':
    with get_context('spawn').Pool(3,maxtasksperchild=1) as p: p.map(one,sys.argv[1].split(','),chunksize=1)
