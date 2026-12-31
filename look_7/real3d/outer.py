"""outer.py : where in depth the networks mark the real eye below all vessels, and the signal there, beside simulated scans. Numbers only."""
import json,sys; sys.path.insert(0,'SCRATCH/t3c')
from read2 import *
from scipy.ndimage import label
np.set_printoptions(precision=2,suppress=True,linewidth=170)
R=json.load(open(S+'/t3c/result2.json'))
print('sim outer % under, beside:',{k:np.round(np.mean(v['sim'],0)[2:4],3) for k,v in R.items()}); print('real:',{k:np.round(v['real'][:2],3) for k,v in R.items()})
f=np.load(S+'/real3d/flat.npz'); real=N.reading(np.moveaxis(np.log(np.maximum(f['g'],1e-2)),2,0).astype(np.float32)); V={'real':(real,f['r'],None)}
for e in (531,533,534,535):
    d=np.load(f'{S}/t3c/data2/{e}.npz'); V[e]=(N.reading(np.moveaxis(d['S'].astype(np.float32),2,0)),d['r'],np.moveaxis(d['y'].astype(bool),2,0))
B=[(a/100,a/100+.05) for a in range(45,100,5)]; print('bands',[b[0] for b in B])
for n,(x,r,y) in V.items():
    w,b=regions(x,r); s=G(x,(1,.5,.8))
    print(n,'signal under-beside',np.array([x[zone(*k)][:,w].mean()-x[zone(*k)][:,b].mean() for k in B]),'\n   sd beside, smoothed ',np.array([s[zone(*k)][:,b].std() for k in B]),'\n   99.9 % beside, smoothed',np.array([np.quantile(s[zone(*k)][:,b],.999) for k in B]),'\n   99 % under, smoothed   ',np.array([np.quantile(s[zone(*k)][:,w],.99) for k in B]))
    if y is not None: print('   truth % under',np.array([100*y[zone(*k)][:,w].mean() for k in B]))
w,b=regions(real,f['r'])
for n in ('E1','E2','S1','S2','N1'):
    a=np.unpackbits(np.load(f'/dev/shm/d/z/real_{n}.npy'))[:real.size].reshape(real.shape).astype(bool)
    print(n,'real marked % under',np.array([100*a[zone(*k)][:,w].mean() for k in B]),'beside',np.array([100*a[zone(*k)][:,b].mean() for k in B]))
    l,c=label(a[zone(.70,.98)]); z=np.bincount(l.ravel())[1:]; print('   pieces',c,'sizes',np.sort(z)[::-1][:10],'share in rows (top 5 rows of 240) %.2f'%(np.sort(a[zone(.75,.95)].sum((0,2)))[::-1][:5].sum()/max(a[zone(.75,.95)].sum(),1)))
