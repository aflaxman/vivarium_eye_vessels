import sys; sys.path.insert(0,'/dev/shm/d/hunt/work_single')
from feat1 import *
from run_eq import allp
from prof import faz
from link import link,course
from scipy import ndimage as nd
def fn(D):
    f={}; I=D['I']; L=D['lines']; M=faz(I); d=nd.distance_transform_edt(~M); cy,cx=nd.center_of_mass(M) if M.any() else (150,150)
    P=np.concatenate([l['prof'] for l in L]); w,pk=width(P); t=np.concatenate([l['t'] for l in L]); q=np.concatenate([l['q'] for l in L]); n=np.array([len(l['prof']) for l in L]); st=np.r_[0,np.cumsum(n)]
    dd=nd.map_coordinates(d,q.T,order=1,mode='nearest'); out=dd>5
    ax=np.abs(t[:,1])>0.9; ay=np.abs(t[:,0])>0.9; vy=np.abs(q[:,0]-cy); vx=np.abs(q[:,1]-cx); side=vx>vy
    for nm,s in (('left/right',side&out),('above/below',~side&out)):
        f[f'peak y/x {nm}']=pk[ay&s].mean()/pk[ax&s].mean(); f[f'number y/x {nm}']=(ay&s).sum()/(ax&s).sum()
    f['peak y/x mean of sectors']=np.sqrt(f['peak y/x left/right']*f['peak y/x above/below']); f['number y/x mean of sectors']=np.sqrt(f['number y/x left/right']*f['number y/x above/below'])
    for nm,s in (('top third',q[:,0]<100),('middle third',(q[:,0]>=100)&(q[:,0]<200)),('bottom third',q[:,0]>=200)): f[f'peak y/x {nm}']=pk[ay&s&out].mean()/pk[ax&s&out].mean()
    # same line width by brightness (alike?)
    a=[];b=[]
    for i in np.flatnonzero(n>=20):
        s=slice(st[i],st[i+1]); o=np.argsort(pk[s]); k=len(o)//4; ww=w[s]; a.append(np.median(ww[o[:k]])); b.append(np.median(ww[o[-k:]]))
    f['same line: dim/bright width']=np.mean(a)/np.mean(b)
    # best courses
    C=nd.spline_filter(I,3,mode='nearest'); ch,_,_,_=link(L); K=[course(L,r,C) for r in ch]; med=np.median(pk[out]); K=[k for k in K if nd.map_coordinates(d,k[0].T,order=1,mode='nearest').min()>2]
    ln=np.array([k[2] for k in K]); mb=np.array([np.median(k[1]) for k in K])/med; cv=np.array([k[1].std()/k[1].mean() for k in K]); mi=np.array([np.percentile(k[1],10)/np.median(k[1]) for k in K]); chd=np.array([np.hypot(*(k[0][0]-k[0][-1]))/k[2] for k in K])
    o=np.argsort(-ln)[:15]; f['15 longest: length px']=ln[o].mean(); f['15 longest: brightness/median']=mb[o].mean(); f['15 longest: cv']=cv[o].mean(); f['15 longest: chord/arc']=chd[o].mean()
    o=np.argsort(-(ln*mb))[:15]; f['15 best: length px']=ln[o].mean(); f['15 best: brightness']=mb[o].mean(); f['15 best: cv']=cv[o].mean(); f['15 best: p10/median']=mi[o].mean(); f['15 best: chord/arc']=chd[o].mean()
    s=(ln>=15); o=np.argsort(-np.where(s,mb,0))[:15]; f['15 brightest >150um: brightness']=mb[o].mean(); f['15 brightest: length']=ln[o].mean(); f['15 brightest: cv']=cv[o].mean(); f['15 brightest: p10/median']=mi[o].mean()
    for c in (1.2,1.5): s=mb>c; f[f'courses brighter {c}: mean length']=ln[s].mean(); f[f'courses brighter {c}: per mm2']=s.sum()/(d>2).sum()*1e4; f[f'courses brighter {c}: cv']=cv[s].mean()
    s=(ln>=20); f['corr length-brightness of courses']=np.corrcoef(ln,mb)[0,1]; f['sd of course brightness >200um']=mb[s].std()
    return f
if __name__=='__main__':
    for c in ('cache_eq','cache'): print(c); table(allp(fn,c),thr=0.0 if c=='cache' else 0.25)
