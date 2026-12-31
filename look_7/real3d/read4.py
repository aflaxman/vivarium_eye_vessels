"""read4.py : S, Z and B on simulated scans with the lines and on the real eye: whole, and the last plane by itself. Numbers only."""
from read2 import *
f=np.load(S+'/real3d/flat.npz'); real=N.reading(np.moveaxis(np.log(np.maximum(f['g'],1e-2)),2,0).astype(np.float32)); rr=f['r']; Rr=regions(real,rr)
D={e:np.load(f'{S}/t3c/data3/{e}.npz') for e in (519,520,531,533,534,535)}; X={e:N.reading(np.moveaxis(d['Z'].astype(np.float32),2,0)) for e,d in D.items()}; Y={e:np.moveaxis(d['y'].astype(bool),2,0) for e,d in D.items()}; K={e:~(BD(Y[e],np.ones((3,3,3)))&~Y[e]) for e in D}; Rg={e:regions(X[e],D[e]['r']) for e in D}; q=lambda r:(r>.6)&(r<1.2); out={}
print('net | t | Dice all, above .9, deep under wide | last plane % sim | deep under/beside sim || real: last plane %, .90-.98 %, .70-.90 %, deep under/beside, deep beside %')
for n in ('S1','S2','Z1','Z2','B1','B2'):
    net=N.UNet(); net.load_state_dict(torch.load(S+f'/t3c/{n}.pt',weights_only=True)); net=net.eval().to(memory_format=N.LAST); A={e:N.answer(net,x) for e,x in X.items()}
    t=max(np.linspace(.05,.95,37),key=lambda t:np.mean([dice(A[e]>t,Y[e],K[e]) for e in (519,520)])); v=[]
    for e in (531,533,534,535):
        m=A[e]>t; w=Rg[e][0][None]&(np.arange(110)>=50)[:,None,None]; v.append([dice(m,Y[e],K[e]),dice(m[:100],Y[e][:100],K[e][:100]),dice(m,Y[e],K[e]&w),100*m[109][q(D[e]['r'])].mean(),shares(m,*Rg[e])[2]])
    a=N.answer(net,real)>t; Q=q(rr); s=shares(a,*Rr); o=[100*a[109][Q].mean(),100*a[100:108][:,Q].mean(),100*a[80:100][:,Q].mean(),s[2],s[3]]; out[n]=[float(t),np.mean(v,0).tolist(),[float(z) for z in o]]; print(n,round(float(t),2),np.round(np.mean(v,0),3),'||',np.round(o,3),flush=True)
json.dump(out,open(S+'/t3c/result4.json','w'))
