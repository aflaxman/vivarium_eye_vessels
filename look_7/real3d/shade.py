"""shade.py: how much weaker still tissue is under wide vessels, and how rows move in depth, in the real volume. Numbers only."""
import numpy as np; from scipy.ndimage import gaussian_filter as G,binary_dilation as BD
np.set_printoptions(precision=2,suppress=True,linewidth=160)
m=np.load('maps.npz'); ilm,ez=m['ilm'],m['rpe']; d=np.load('flat.npz'); g,r=d['g'],d['r']; DZ=1.74
s=10**((np.load('vol/s1.npy').astype(np.float32)/4)/10); print('structure',s.shape,'ilm',ilm.shape)
if s.shape!=(240,448,s.shape[2]): raise SystemExit('shape')
t=(np.arange(-10,130)+.5)/100; S=np.empty((240,448,140),np.float32)
for k,u in enumerate(t):
    a=np.clip(ilm+u*(ez-ilm),0,s.shape[2]-2); i=a.astype(int); w=a-i; S[...,k]=np.take_along_axis(s,i[...,None],2)[...,0]*(1-w)+np.take_along_axis(s,(i+1)[...,None],2)[...,0]*w
q=(r>.6)&(r<1.3); top=G(g[...,20:46].max(-1),(.5,1)); e=np.quantile(top[q],[.0,.5,.9,.95,.98,1.])
near=BD(q&(top>e[2]),iterations=4)
def band(a,b): return G(S[...,10+int(a*100):10+int(b*100)].mean(-1),(0,0))
base=q&~near
print('still tissue under vessels of the upper slab by their brightness, over what lies beside in the same rows (1 = no shadow)')
Z=((.32,.46),(.48,.62),(.64,.78),(.80,.92),(.95,1.05),(1.08,1.25))
print('lo-hi quantile  ',*[f'{a:.2f}-{b:.2f}' for a,b in Z])
for lo,hi,n in ((e[2],e[3],'.90-.95'),(e[3],e[4],'.95-.98'),(e[4],e[5]+1,'.98-1')):
    k=q&(top>=lo)&(top<hi); out=[]
    for a,b in Z:
        f=band(a,b); L=[]
        for y in range(240):
            i=np.nonzero(k[y])[0]
            for x in i:
                w=slice(max(0,x-25),x+26); bb=base[y,w]
                if bb.sum()>=8: L.append((f[y,x],f[y,w][bb].mean()))
        L=np.array(L); out.append(L[:,0].sum()/L[:,1].sum())
    print(n,k.sum(),np.array(out))
# rows in depth
c=np.median(ilm[:,100:348]*DZ,1); sm=G(c,6); dd=np.diff(c); print('row to row change of the surface, um: median abs',np.median(abs(dd)),' sd',dd.std(),' quantiles',np.quantile(abs(dd),[.5,.9,.98,1]))
print('range over the scan um',np.ptp(c),' about its smooth course (6 rows) sd',(c-sm).std(),' autocorrelation of the changes',[round(float(np.corrcoef(dd[:-l],dd[l:])[0,1]),2) for l in (1,2,3,5)])
h=ilm*DZ; tilt=np.array([np.polyfit(np.arange(448)*5.24e-3,h[y],1)[0] for y in range(240)]); print('tilt um/mm: change row to row sd',np.diff(tilt).std())
