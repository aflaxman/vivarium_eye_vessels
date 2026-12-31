"""read.py : one reading of all networks and of the threshold. Numbers only."""
import sys,os,glob,json; os.environ.setdefault('OMP_NUM_THREADS','4')
import numpy as np,torch; from scipy.ndimage import gaussian_filter as G,binary_dilation as BD
S='SCRATCH'; sys.path[:0]=[S+'/t3c',S+'/t3d/code']
import importlib.util; sp=importlib.util.spec_from_file_location('t3cnet',S+'/t3c/net.py'); N=importlib.util.module_from_spec(sp); sp.loader.exec_module(N); torch.set_num_threads(4)
zone=lambda a,b:slice(10+int(round(a*100)),10+int(round(b*100)))
def wide_map(x):                 # wide vessels from above, by the brightness alone, one rule for real and simulated: the brightest 8 % of the smoothed top slab
    s=G(x[zone(.05,.36)].max(0),(1,2)); return s
def regions(x,r):
    q=(r>.6)&(r<1.2); s=wide_map(x); w=(s>=np.quantile(s[q],.92))&q; return w,q&~BD(w,iterations=6)
def shares(m,w,b):
    o=m[zone(.75,.95)]; d=m[zone(.48,.64)]; return [100*o[:,w].mean(),100*o[:,b].mean(),d[:,w].mean()/max(d[:,b].mean(),1e-9),100*d[:,b].mean()]
def dice(m,y,k): return 2*(m&y&k).sum()/((m&k).sum()+(y&k).sum())
def main():
    D={e:np.load(f'{S}/t3c/data3/{e}.npz') for e in (519,520,531,533,534,535)}
    X={e:N.reading(np.moveaxis(d['Z'].astype(np.float32),2,0)) for e,d in D.items()}; Y={e:np.moveaxis(d['y'].astype(bool),2,0) for e,d in D.items()}
    f=np.load(S+'/real3d/flat.npz'); real=N.reading(np.moveaxis(np.log(np.maximum(f['g'],1e-2)),2,0).astype(np.float32)); rr=f['r']
    K={e:~(BD(Y[e],np.ones((3,3,3)))&~Y[e]) for e in D}; Rg={e:regions(X[e],D[e]['r']) for e in D}; Rr=regions(real,rr)
    methods={'threshold':lambda x:G(x,(1.2,.5,.9))}
    for p in sorted(glob.glob(S+'/t3c/[ESZ][0-9].pt')):
        net=N.UNet(); net.load_state_dict(torch.load(p,weights_only=True)); net=net.eval().to(memory_format=N.LAST); methods[os.path.basename(p)[:-3]]=lambda x,net=net:N.answer(net,x)
    print('truth, simulated'.ljust(12),np.round(np.mean([shares(Y[e],*Rg[e]) for e in (531,533,534,535)],0),2)); out={}
    print('method | Dice all | Dice deep under wide | outer marked % under wide, beside | deep slab under/beside | deep marked beside % || real: the last four')
    for n,h in methods.items():
        A={e:h(X[e]) for e in D}; T=np.quantile(A[519],np.linspace(.6,.995,60)) if n=='threshold' else np.linspace(.05,.95,37)
        t=max(T,key=lambda t:np.mean([dice(A[e]>t,Y[e],K[e]) for e in (519,520)])); v=[]
        for e in (531,533,534,535):
            m=A[e]>t; w=Rg[e][0][None]&(np.arange(110)>=50)[:,None,None]; v.append([dice(m,Y[e],K[e]),dice(m,Y[e],K[e]&w),*shares(m,*Rg[e])])
        a=h(real)>t; out[n]=dict(t=float(t),sim=np.array(v).tolist(),real=[float(q) for q in shares(a,*Rr)]); print(n.ljust(10),round(float(t),2),np.round(np.mean(v,0),3),'||',np.round(out[n]['real'],3),flush=True); np.save(f'/dev/shm/d/z/real3_{n}.npy',np.packbits(a))
    json.dump(out,open(S+'/t3c/result3.json','w'))
if __name__=='__main__': main()
