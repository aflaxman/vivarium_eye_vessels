import sys; sys.path.insert(0,'/dev/shm/d/hunt/work_single')
from feat1 import *
from scipy import ndimage as nd
def sk(x): return ((x-x.mean())**3).mean()/x.std()**3
def feats2(D):
    f={}; L=D['lines']; I=D['I']
    P=np.concatenate([l['prof'] for l in L]); w,pk=width(P); q=np.concatenate([l['q'] for l in L]); t=np.concatenate([l['t'] for l in L])
    n=np.array([len(l['prof']) for l in L]); idx=np.repeat(np.arange(len(L)),n); med=np.median(pk)
    for p in (5,10,25,75,90,95,99,99.7): f[f'peak p{p}/median']=np.percentile(pk,p)/med
    f['log peak sd']=np.log(np.maximum(pk,5)).std(); f['log peak skew']=sk(np.log(np.maximum(pk,5)))
    # local reference: gaussian weighted mean of the peaks around (sigma 15, 30 px)
    for s in (8,15,30):
        A=np.zeros((300,300));B=np.zeros((300,300)); yi=np.clip(np.round(q[:,0]).astype(int),0,299); xi=np.clip(np.round(q[:,1]).astype(int),0,299)
        np.add.at(A,(yi,xi),pk); np.add.at(B,(yi,xi),1); a=nd.gaussian_filter(A,s); b=nd.gaussian_filter(B,s); ref=(a/np.maximum(b,1e-9))[yi,xi]
        r=pk/ref; f[f'regional sd of ref s{s*10}um']=ref.std()/ref.mean(); f[f'local rel sd s{s*10}um']=r.std(); f[f'local rel skew s{s*10}um']=sk(r); f[f'local rel p99 s{s*10}um']=np.percentile(r,99)
    # angle dependence: second harmonic
    c2=t[:,1]**2-t[:,0]**2; s2=2*t[:,0]*t[:,1]          # +1 along x, -1 along y
    f['peak harmonic x-y']=np.mean(pk*c2)/np.mean(c2**2)/pk.mean(); f['width harmonic x-y']=np.mean((w-w.mean())*c2)/np.mean(c2**2)/w.mean()
    f['number harmonic x-y']=np.mean(c2)*2; f['peak harmonic oblique']=np.mean((pk-pk.mean())*s2)/np.mean(s2**2)/pk.mean()
    pkc=pk-pk.mean(); f['peak harmonic x-y centred']=np.mean(pkc*c2)/np.mean(c2**2)/pk.mean()
    ax=np.abs(t[:,1])>0.9; ay=np.abs(t[:,0])>0.9; ob=~ax&~ay
    f['skew x-lines']=sk(pk[ax]); f['skew y-lines']=sk(pk[ay]); f['skew oblique']=sk(pk[ob]); f['p95/med x']=np.percentile(pk[ax],95)/np.median(pk[ax]); f['p95/med y']=np.percentile(pk[ay],95)/np.median(pk[ay])
    f['corr w pk x']=np.corrcoef(w[ax],pk[ax])[0,1]; f['corr w pk y']=np.corrcoef(w[ay],pk[ay])[0,1]; f['corr w pk obl']=np.corrcoef(w[ob],pk[ob])[0,1]
    # width by brightness class
    qs=np.quantile(pk,[0,.1,.25,.5,.75,.9,.97,1]); 
    for j in range(7): 
        m=(pk>=qs[j])&(pk<=qs[j+1]); f[f'width at peak class {j}']=np.median(w[m]); f[f'share wide>5px class {j}']=(w[m]>5).mean()
    f['share wide >5px']=(w>5).mean(); f['share narrow <1.6px']=(w<1.6).mean(); f['width median']=np.median(w)
    # along: step to step ups and downs separated for x and y lines
    for nme,sel in (('x',ax),('y',ay),('all',np.ones(len(ax),bool))):
        for lag in (2,4,8):
            i=np.arange(len(pk)-lag); ok=(idx[i]==idx[i+lag])&sel[i]&sel[i+lag]; i=i[ok]
            f[f'|dpeak| lag{lag*5}um {nme}']=np.mean(np.abs(pk[i+lag]-pk[i]))/pk.mean()
    # ends: last 6 samples against the body
    lo=[l for l in L if l['L']>=8]; e=[]; prof=[]
    for l in lo:
        pp=l['prof'][:,C0-1:C0+2].max(1)
        for z in (pp,pp[::-1]): prof.append(z[:16]/np.median(z))
    prof=np.array(prof); 
    for j in (0,1,2,4,6,8,12): f[f'end profile {j*5}um']=prof[:,j].mean()
    f['ends abrupt share (>0.9 of median)']=(prof[:,0]>0.9).mean(); f['ends faded share (<0.4)']=(prof[:,0]<0.4).mean()
    return f
if __name__=='__main__':
    F=allpics(feats2); pickle.dump(F,open(W+'feat2.pkl','wb')); table(F,thr=0.12)
