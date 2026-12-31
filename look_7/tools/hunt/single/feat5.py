import sys; sys.path.insert(0,'/dev/shm/d/hunt/work_single')
from feat1 import *
from run_eq import allp
from prof import faz
from scipy import ndimage as nd
def fn(D):
    f={}; I=D['I']; L=D['lines']; M=faz(I); d=nd.distance_transform_edt(~M); 
    L=[l for l in L if nd.map_coordinates(d,l['q'].T,order=1,mode='nearest').min()>5]
    P=np.concatenate([l['prof'] for l in L]); w,pk=width(P); t=np.concatenate([l['t'] for l in L]); n=np.array([len(l['prof']) for l in L]); st=np.r_[0,np.cumsum(n)]
    # within one line: width at its dimmest quarter over width at its brightest quarter
    for m in (16,24):
        a=[];b=[];c=[]
        for i in np.flatnonzero(n>=m):
            s=slice(st[i],st[i+1]); o=np.argsort(pk[s]); k=len(o)//4; ww=w[s]; a.append(np.median(ww[o[:k]])); b.append(np.median(ww[o[-k:]])); c.append(np.corrcoef(ww,pk[s])[0,1] if ww.std()>0 else 0)
        a=np.array(a);b=np.array(b); f[f'same line >{m//2*10}um: width dim quarter']=a.mean(); f[f'same line >{m//2*10}um: width bright quarter']=b.mean(); f[f'same line >{m//2*10}um: dim/bright width']=a.mean()/b.mean(); f[f'same line >{m//2*10}um: median ratio']=np.median(a/b); f[f'same line >{m//2*10}um: corr']=np.mean(c)
    # sharpness: the steepest slope of either flank
    g=np.abs(np.diff(P,axis=1))/0.5; sl=np.minimum(g[:,C0-7:C0].max(1),g[:,C0:C0+7].max(1)); rel=sl/np.maximum(pk,1)
    ax=np.abs(t[:,1])>0.9; ay=np.abs(t[:,0])>0.9; med=np.median(pk)
    for nm,s in (('all',pk>0),('bright',pk>1.3*med),('mid',(pk>0.7*med)&(pk<1.3*med)),('dim',pk<0.7*med)):
        f[f'slope y/x {nm}']=sl[ay&s].mean()/sl[ax&s].mean(); f[f'rel slope y/x {nm}']=rel[ay&s].mean()/rel[ax&s].mean(); f[f'width y/x {nm}']=np.median(w[ay&s])/np.median(w[ax&s]); f[f'peak y/x {nm}']=pk[ay&s].mean()/pk[ax&s].mean(); f[f'share y/x {nm}']=(ay&s).sum()/(ax&s).sum()
        f[f'rel slope {nm}']=rel[s].mean()
    f['slope/width y/x']=(pk[ay].mean()/np.median(w[ay]))/(pk[ax].mean()/np.median(w[ax]))
    # finer angle classes
    an=np.degrees(np.arctan2(np.abs(t[:,0]),np.abs(t[:,1])))
    for a,b in ((0,15),(15,30),(30,45),(45,60),(60,75),(75,90)): m=(an>=a)&(an<b); f[f'peak at {a}-{b} deg / all']=pk[m].mean()/pk.mean(); f[f'width at {a}-{b} deg']=np.median(w[m])
    # grain of the dim places and of the dark middle
    g2=nd.gaussian_filter(I,2.0); out=d>5; dim=out&(g2<np.quantile(g2[out],.3))
    fz=nd.distance_transform_edt(M)>6
    for nm,m in (('dim',dim),('faz',fz)):
        if m.sum()<200: 
            for z in ('x1','x2','x3','y1','y2','y3'): f[f'{nm} ac {z}']=np.nan
            continue
        z=I-g2*0-I[m].mean(); v=(z[m]**2).mean()
        for s in (1,2,3):
            mm=m[:,s:]&m[:,:-s]; f[f'{nm} ac x{s}']=(z[:,s:]*z[:,:-s])[mm].mean()/v; mm=m[s:]&m[:-s]; f[f'{nm} ac y{s}']=(z[s:]*z[:-s])[mm].mean()/v
    # size of the 60 brightest peaks
    m=(I==nd.maximum_filter(I,5))&out; y,x=np.nonzero(m); k=(y>6)&(y<293)&(x>6)&(x<293); y,x=y[k],x[k]; o=np.argsort(-I[y,x])[:60]; ar=[]
    for a,b in zip(y[o],x[o]):
        p=I[a-6:a+7,b-6:b+7]; lab,_=nd.label(p>0.6*I[a,b]); ar.append((lab==lab[6,6]).sum())
    f['top60 area >0.6 peak px']=np.mean(ar); f['top60 median area']=np.median(ar)
    # coherence of direction
    for s in (2,4,7):
        gy=nd.gaussian_filter(I,1.0,order=(1,0)); gx=nd.gaussian_filter(I,1.0,order=(0,1)); a=nd.gaussian_filter(gx*gx,s); b=nd.gaussian_filter(gy*gy,s); c=nd.gaussian_filter(gx*gy,s); co=np.sqrt((a-b)**2+4*c*c)/(a+b+1e-9); f[f'direction coherence s{s}']=(co[out]*(a+b)[out]).sum()/(a+b)[out].sum()
    return f
if __name__=='__main__':
    for c in ('cache_eq','cache'): print(c); table(allp(fn,c),thr=0.27 if c=='cache_eq' else 0.33)
