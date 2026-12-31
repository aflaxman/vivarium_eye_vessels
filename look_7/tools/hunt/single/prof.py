import sys; sys.path.insert(0,'/dev/shm/d/hunt/work_single')
from feat1 import *
from run_eq import allp
from scipy import ndimage as nd
def faz(I):
    g=nd.gaussian_filter(I,7.0); t=0.55*np.median(g); lab,n=nd.label(g<t); 
    c=np.bincount(lab[110:190,110:190].ravel(),minlength=n+1); c[0]=0; m=lab==c.argmax() if c.max()>0 else np.zeros_like(I,bool); return nd.binary_fill_holes(m)
CL=[0,.1,.25,.5,.75,.9,.97,1]
def fn(D):
    I=D['I']; L=D['lines']; M=faz(I); d=nd.distance_transform_edt(~M)-nd.distance_transform_edt(M)
    P=np.concatenate([l['prof'] for l in L]); w,pk=width(P); q=np.concatenate([l['q'] for l in L]); t=np.concatenate([l['t'] for l in L]); dd=nd.map_coordinates(d,q.T,order=1,mode='nearest')
    n=np.array([len(l['prof']) for l in L]); long=np.repeat(n,n)>=24
    f={'faz area mm2':M.sum()/1e4}
    out=dd>5; qs=np.quantile(pk[out],CL); f['_p']=[]
    for j in range(7):
        m=(pk>=qs[j])&(pk<=qs[j+1])&out; pr=P[m]/pk[m][:,None]; s=(pr.mean(0)+pr.mean(0)[::-1])/2; f['_p'].append(s[C0:])
        f[f'w class{j} outside']=np.median(w[m]); f[f'w class{j} outside in long lines']=np.median(w[m&long]); f[f'w class{j} outside in short lines']=np.median(w[m&~long]); f[f'long share class{j}']=long[m].mean()
        ax=np.abs(t[:,1])>0.9; ay=np.abs(t[:,0])>0.9
        f[f'w class{j} along x']=np.median(w[m&ax]); f[f'w class{j} along y']=np.median(w[m&ay])
    m=dd<-6; f['w inside faz']=np.median(w[m]) if m.sum()>20 else np.nan; f['pk inside faz']=np.median(pk[m]) if m.sum()>20 else np.nan; f['line mm/mm2 inside faz']=m.sum()*0.5/max((d<-6).sum(),1)*100
    # by brightness in fixed grey steps
    for a,b in ((10,20),(20,30),(30,40),(40,50),(50,70),(70,90),(90,120),(120,170)):
        m=(pk>=a)&(pk<b)&out; f[f'w at grey {a}-{b}']=np.median(w[m]); 
    return f
if __name__=='__main__':
    F=allp(fn,'cache_eq'); p={k:np.mean([x.pop('_p') for x in F[k]],0) for k in F}; table(F,thr=0.1)
    print('mean cross profile / peak, u=0..6 px in 0.5 steps')
    for j in range(7):
        print(f'class {CL[j]:.2f}-{CL[j+1]:.2f} real',' '.join(f'{v:.2f}' for v in p['real'][j])); print('               made',' '.join(f'{v:.2f}' for v in p['made'][j]))
