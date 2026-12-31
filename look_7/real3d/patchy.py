"""patchy.py : how patchy the light and the flow are near the photoreceptors, in the real volume and in simulated scans. Numbers only."""
import numpy as np,sys; from scipy.ndimage import gaussian_filter as G
np.set_printoptions(precision=2,suppress=True,linewidth=190); np.seterr(all='ignore')
m=np.load('maps.npz'); ilm,ez=m['ilm'],m['rpe']; d=np.load('flat.npz'); g,r=d['g'],d['r']
s=10**((np.load('vol/s1.npy').astype(np.float32)/4)/10); S=np.empty((240,448,110),np.float32)
for k,u in enumerate((np.arange(-10,100)+.5)/100):
    a=np.clip(ilm+u*(ez-ilm),0,s.shape[2]-2); i=a.astype(int); w=a-i; S[...,k]=np.take_along_axis(s,i[...,None],2)[...,0]*(1-w)+np.take_along_axis(s,(i+1)[...,None],2)[...,0]*w
D=range(60,110,4)                      # .50 .. .98
def sheet(v,k): return np.log(np.maximum(v[...,k:k+2].mean(-1),1e-3))
def spread(L,q,ry,rx):                 # sd left after smoothing over 5, 10, 20, 40, 80 um, rows' own level taken out
    L=L-np.median(L,1,keepdims=True); out=[]
    for um in (5,10,20,40,80):
        a=G(L*q,(um/ry,um/rx))/np.maximum(G(q.astype(float),(um/ry,um/rx)),.3); b=G(L*q,(160/ry,160/rx))/np.maximum(G(q.astype(float),(160/ry,160/rx)),.3); out.append((a-b)[q].std())
    return np.array(out)
def acf(L,q):
    L=(L-np.median(L,1,keepdims=True)); L=(L-G(L,(8,25)))*q; f=lambda a,b:(a*b).sum()/np.sqrt((a*a).sum()*(b*b).sum())
    return np.array([f(L[:,:-k],L[:,k:]) for k in (1,2,3,4,6,8)]+[f(L[:-k],L[k:]) for k in (1,2,3)])
q=(r>.6)&(r<1.2); top=G(g[...,20:46].max(-1),(1,2)); q&=top<np.quantile(top[q],.85)
def report(n,v,q,ry,rx):
    print(n,'  sd after smoothing 5 10 20 40 80 um | same A-scan distance 1 2 3 4 6 8, rows 1 2 3')
    for k in D: L=sheet(v,k); print('  %.2f'%((k-10)/100),'level %.2f'%np.median(L[q]),spread(L,q,ry,rx),acf(L,q))
if __name__=='__main__':
    report('real reflectance',S,q,11.2,5.24); report('real flow',g,q,11.2,5.24)
    print('flow with reflectance, same place, log:',np.array([np.corrcoef((sheet(g,k)-np.median(sheet(g,k),1,keepdims=True))[q],(sheet(S,k)-np.median(sheet(S,k),1,keepdims=True))[q])[0,1] for k in D]))
    z=np.load('../t3c/data2/533.npz'); v=np.exp(z['S'].astype(np.float32)); rs=z['r']; t=G(v[...,20:46].max(-1),(1,2)); Q=(rs>.6)&(rs<1.2); Q&=t<np.quantile(t[Q],.85); report('simulated flow',v,Q,10.5,5.26)
