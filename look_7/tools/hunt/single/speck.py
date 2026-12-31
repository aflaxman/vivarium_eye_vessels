import sys; sys.path.insert(0,'/dev/shm/d/hunt/work_single')
from feat1 import auc
from vessel_numbers import dark_middle,load
import numpy as np
from scipy import ndimage as nd
H='/dev/shm/d/hunt/'
yy,xx=np.mgrid[-4:5,-4:5]; rr=np.hypot(yy,xx); ring=(rr>=2.5)&(rr<=4.0); ring=ring/ring.sum(); four=np.zeros((3,3)); four[[0,2,1,1],[1,1,0,2]]=.25
def fn(p):
    I=load(p); M=dark_middle(I); d=nd.distance_transform_edt(~M); out=d>5; out[:5]=out[-5:]=0; out[:,:5]=out[:,-5:]=0; p99=np.percentile(I,99); A=out.sum()/1e4
    pk=(I==nd.maximum_filter(I,3))&out; f4=nd.convolve(I,four)/np.maximum(I,1); rg=nd.convolve(I,ring)/np.maximum(I,1); g=I/p99; f={}
    lx=(np.roll(I,1,1)+np.roll(I,-1,1))/2/np.maximum(I,1); ly=(np.roll(I,1,0)+np.roll(I,-1,0))/2/np.maximum(I,1)
    for a,b in ((.3,.5),(.5,.8),(.8,1.1),(1.1,9)):
        m=pk&(g>=a)&(g<b); f[f'peaks {a}-{b} p99: /mm2']=m.sum()/A; f[f'peaks {a}-{b}: four neighbours']=f4[m].mean(); f[f'peaks {a}-{b}: p10 of four neighbours']=np.percentile(f4[m],10); f[f'peaks {a}-{b}: beside in x']=lx[m].mean(); f[f'peaks {a}-{b}: above/below']=ly[m].mean(); f[f'peaks {a}-{b}: ring 2.5-4 px']=rg[m].mean()
    for t in (.5,.8):
        for s in (.5,.45,.4): m=pk&(g>=t)&(f4<s); f[f'specks >{t} p99, neighbours <{s}: /mm2']=m.sum()/A
        m=pk&(g>=t)&(rg<.12); f[f'lonely peaks >{t} p99, ring <0.12: /mm2']=m.sum()/A
        m=pk&(g>=t)&(rg<.15)&(f4<.5); f[f'lonely specks >{t} p99: /mm2']=m.sum()/A
    return f
R=[fn(f'{H}real/{i:02d}_deep.png') for i in range(1,35)]; Md=[fn(f'{H}made/{i:02d}_deep.png') for i in range(1,25)]; rows=[]
for k in R[0]:
    r=np.array([x[k] for x in R]);m=np.array([x[k] for x in Md]); a=auc(r,m); rows.append((-abs(a-.5),f'{k:48s} real {r.mean():7.3f} +- {r.std():6.3f} made {m.mean():7.3f} +- {m.std():6.3f} AUC {a:.3f} (1-12 {auc(r,m[:12]):.2f} 13-24 {auc(r,m[12:]):.2f})'))
rows.sort(); print('\n'.join(x[1] for x in rows))
