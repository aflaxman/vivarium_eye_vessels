import sys,pickle; sys.path.insert(0,'/dev/shm/d/hunt/work_single')
from vessel_numbers import *
W='/dev/shm/d/hunt/work_single/'
def num(I,D):
    M=dark_middle(I); d=nd.distance_transform_edt(~M); out=d>5; L=D['lines']; q=np.concatenate([l['q'][::2] for l in L]); t=np.concatenate([l['t'][::2] for l in L]); w=nd.map_coordinates(d,q.T,order=1,mode='nearest')>5; n=np.c_[t[:,1],-t[:,0]]
    pr=lambda A: nd.map_coordinates(nd.spline_filter(A,3,mode='nearest'),[q[:,0][:,None]+n[:,0][:,None]*U,q[:,1][:,None]+n[:,1][:,None]*U],order=3,mode='nearest',prefilter=False)
    wi,pk=width(pr(I)); cy,cx=nd.center_of_mass(M); ax=np.abs(t[:,1])>.9; ay=np.abs(t[:,0])>.9; side=np.abs(q[:,1]-cx)>np.abs(q[:,0]-cy); r={}
    r['peak y/x']=np.sqrt(np.prod([pk[ay&s&w].mean()/pk[ax&s&w].mean() for s in (side,~side)])); r['width of lines along rows']=wi[ax&w].mean(); r['width of lines across rows']=wi[ay&w].mean()
    we,pe=width(pr(eq(I))); a,b=np.quantile(pe,[.1,.25]); r['faint width']=np.median(we[(pe>=a)&(pe<=b)])
    g=I/np.percentile(I,99); m=(I==nd.maximum_filter(I,3))&out&(g>=1.1); m[:2]=m[-2:]=0; m[:,:2]=m[:,-2:]=0; r['beside in x']=((np.roll(I,1,1)+np.roll(I,-1,1))/2/np.maximum(I,1))[m].mean(); r['above/below']=((np.roll(I,1,0)+np.roll(I,-1,0))/2/np.maximum(I,1))[m].mean()
    r['p99.9/p99']=np.percentile(I,99.9)/np.percentile(I,99)
    F=np.abs(np.fft.rfft(I-I.mean(),axis=1))**2; k=300/np.arange(1,151); P=F[:,1:].mean(0); r['power 30-50um along rows /all']=P[(k>=3)&(k<5)].sum()/P.sum(); r['power 50-100um along rows /all']=P[(k>=5)&(k<10)].sum()/P.sum()
    return r
def run(k,ids,s):
    R=[]
    for i in ids:
        D=pickle.load(open(f'{W}cache/{k}_{i:02d}.pkl','rb')); I=D['I'] if s==0 else nd.gaussian_filter1d(D['I'],s,axis=1,mode='nearest'); R.append(num(I,D))
    return {k:(np.mean([r[k] for r in R]),np.std([r[k] for r in R])) for k in R[0]}
ro=run('real',range(1,34,3),0); mo={s:run('made',range(1,24,3),s) for s in (0,.3,.4,.5)}
print(f'{"":36s} real (11 pictures)   made (8): as it is; blurred along x by 0.3, 0.4, 0.5 px')
for k in ro: print(f'{k:36s} {ro[k][0]:.3f} +- {ro[k][1]:.3f}     ',' '.join(f'{mo[s][k][0]:.3f}' for s in mo))
