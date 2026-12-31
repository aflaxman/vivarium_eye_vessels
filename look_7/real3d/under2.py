"""under2.py EYE: flow by depth under wide vessels over beside them, and the wide vessels' own profile: real, and simulated with and without the shadow."""
import sys; S='SCRATCH'; sys.path[:0]=[S+'/wt/src',S+'/real3d']; import pickle,numpy as np; np.set_printoptions(precision=1,suppress=True,linewidth=190)
from scipy.ndimage import gaussian_filter as G,binary_dilation as BD
def read(g,r):
    q=(r>.6)&(r<1.3); top=G(g[...,20:46].max(-1),(.5,1)); c=np.quantile(top[q],[.9,.95,.98]); near=BD(q&(top>c[0]),iterations=4); B=g[q&~near].reshape(-1,110)[:,10:].reshape(-1,20,5).mean((0,2)); o=[B]
    for lo,hi in ((c[1],c[2]),(c[2],1e9)): o.append(g[q&(top>=lo)&(top<hi)][:,10:].reshape(-1,20,5).mean((0,2)))
    return np.array(o)
def sim(e,p):
    from vivarium_eye_vessels.octa import truth,depth_scan; from vivarium_eye_vessels.octa.surfaces import from_layer_grid
    n,s,meta,L=pickle.load(open(f'{S}/t3c/eyes/pk_{e}.pkl','rb'))[:4]; A=truth.volume(n,s,meta,L,(0.,0.),2.4,456); o,st=A['origin_mm'],A['step_mm']; out=[]
    for q in p:
        v=np.moveaxis(depth_scan.scan(A,L,1,q)['flow'][:,::2],0,2); ny,nx,nz=v.shape; X,Y=np.meshgrid(o[2]+st[2]*np.arange(nx),o[1]+st[1]*2*np.arange(ny)); ez=from_layer_grid(L).boundary('EZ',X,Y); g=np.empty((ny,nx,110),np.float32)
        for k,u in enumerate((np.arange(-10,100)+.5)/100): z=np.clip(np.rint((u*ez/1000-o[0])/st[0]).astype(int),0,nz-1); g[...,k]=np.take_along_axis(v,z[...,None],2)[...,0]
        out.append(read(g,np.hypot(X,Y)))
    return out
if __name__=='__main__':
    if sys.argv[1]=='real': d=np.load(S+'/real3d/flat.npz'); print('real\n',read(d['g'],d['r']))
    else:
        import json
        P=json.loads(sys.argv[2])
        for q,o in zip(P,sim(sys.argv[1],P)): print(sys.argv[1],q,'\n',o,flush=True)
