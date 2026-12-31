"""lines.py : light and flow about the ellipsoid zone in fine steps, um from it. Numbers only."""
import numpy as np; from scipy.ndimage import gaussian_filter as G
np.set_printoptions(precision=2,suppress=True,linewidth=200)
m=np.load('maps.npz'); print({k:m[k].shape for k in m.files}); ilm,ez=m['ilm'],m['rpe']; d=np.load('flat.npz'); g,r=d['g'],d['r']; DZ=1.74
import glob; print(glob.glob('*.npy'),[ (f,np.load(f,mmap_mode='r').shape,np.load(f,mmap_mode='r').dtype) for f in glob.glob('*.npy')+glob.glob('vol/*.npy')])
q=(r>.6)&(r<1.2); print('thickness um',np.quantile(((ez-ilm)*DZ)[q],[.05,.5,.95]))
s=10**((np.load('vol/s1.npy').astype(np.float32)/4+60)/10); n=np.load('vol/stage1.npz')['noise'][:,1]; s=s/n[:,None,None]-1; f=G(np.load('dc.npy').astype(np.float32)**2,(0,.8,1.7))
def at(v,u):
    a=np.clip(ilm+u*(ez-ilm),0,v.shape[2]-2); i=a.astype(int); w=a-i; return np.take_along_axis(v,i[...,None],2)[...,0]*(1-w)+np.take_along_axis(v,(i+1)[...,None],2)[...,0]*w
top=G(g[...,20:46].max(-1),(1,2)); q&=top<np.quantile(top[q],.85); U=np.arange(.6,1.13,.01)
I=np.array([at(s,u)[q].mean() for u in U]); F=[at(f,u) for u in U]; M=np.array([x[q].mean() for x in F]); D=np.array([np.median(x[q]) for x in F])
print('u     I mean  flow mean  median  (mean-2.9)/2I  row means 10 50 90 98')
for u,i,a,b,x in zip(U,I,M,D,F):
    R=[x[y][q[y]].mean() for y in range(240) if q[y].sum()>40]; print('%.2f %7.1f %7.2f %7.2f %7.3f'%(u,i,a,b,(a-2.9)/2/i),np.quantile(R,[.1,.5,.9,.98]))
