"""many first numbers of the lines, from the cache; prints AUC table"""
import sys,pickle; sys.path.insert(0,'/dev/shm/d/hunt/work_single')
import numpy as np
from scipy.stats import rankdata
W='/dev/shm/d/hunt/work_single/'
U=np.arange(-6,6.01,0.5); C0=12
def auc(r,m):
    r=np.asarray(r);m=np.asarray(m); ok=np.isfinite(r); r=r[ok]; m=m[np.isfinite(m)]
    k=rankdata(np.r_[r,m]); return (k[len(r):].sum()-len(m)*(len(m)+1)/2)/(len(r)*len(m))
def width(P):
    """fwhm of each profile about the centre, base = 0 (absolute half of the peak)"""
    pk=P[:,C0-1:C0+2].max(1); h=pk/2; w=np.zeros(len(P))
    for sgn in (1,-1):
        d=np.full(len(P),6.0); done=np.zeros(len(P),bool)
        for j in range(1,13):
            a=P[:,C0+sgn*(j-1)]; b=P[:,C0+sgn*j]; hit=(~done)&(b<h)
            f=np.where(a>b,(a-h)/np.where(a>b,a-b,1),0); d[hit]=(j-1+np.clip(f[hit],0,1))*0.5; done|=hit
        w+=d
    return w,pk
def feats(D):
    f={}; L=D['lines']; len_=np.array([l['L'] for l in L])
    f['n lines/mm2']=len(L)/9; f['mean len px']=len_.mean(); f['len p90']=np.percentile(len_,90); f['len p99']=np.percentile(len_,99)
    f['share of length in lines>200um']=len_[len_>20].sum()/len_.sum()
    f['share of length in lines>300um']=len_[len_>30].sum()/len_.sum()
    f['len cv']=len_.std()/len_.mean()
    big=[l for l in L if l['L']>=10]
    allp=np.concatenate([l['prof'] for l in L]); w,pk=width(allp); 
    ls=np.concatenate([[len(l['prof'])]*len(l['prof']) for l in L])
    f['width mean']=w.mean(); f['width sd']=w.std(); f['peak mean']=pk.mean(); f['peak cv']=pk.std()/pk.mean()
    f['peak skew']=((pk-pk.mean())**3).mean()/pk.std()**3
    f['corr width peak']=np.corrcoef(w,pk)[0,1]
    m=allp.mean(0)/allp[:,C0].mean(); s=(m+m[::-1])/2
    for u in (1,1.5,2,2.5,3,3.5,4,5,6): f[f'flank {u}px / peak']=s[C0+int(2*u)]
    f['zero share at 3px']=(allp[:,[C0-6,C0+6]]<=1).mean(); f['zero share at 4px']=(allp[:,[C0-8,C0+8]]<=1).mean(); f['zero share at 2.5']=(allp[:,[C0-5,C0+5]]<=1).mean()
    # along the line
    cv=[];slow=[];ac={k:[] for k in (2,4,6,8,10,14,20)};wv=[];mn=[];bw=[];mu=[];cw=[];wwithin=[]
    num={k:0 for k in ac}; den=0; vtot=[]
    for l in big:
        P=l['prof']; ww,b=width(P); x=np.linspace(-1,1,len(b))
        cv.append(b.std()/b.mean()); r=b-np.polyval(np.polyfit(x,b,1),x); slow.append(r.std()/b.mean()); mn.append(b[2:-2].min()/np.median(b)); mu.append(b.mean()); wv.append(ww.std()); 
        cw.append(ww.mean())
        z=(b-b.mean())/b.mean(); den+=np.mean(z**2)
        for k in ac:
            if len(z)>k+4: num[k]+=np.mean(z[k:]*z[:-k])
    f['along: cv']=np.mean(cv); f['along: cv detrended']=np.mean(slow); f['along: min/median']=np.mean(mn); f['along: width sd']=np.mean(wv)
    for k in ac: f[f'along: ac lag {k*5}um']=num[k]/den
    mu=np.array(mu); f['between lines cv of mean']=mu.std()/mu.mean(); f['icc brightness']=mu.var()/(mu.var()+np.mean([(c*m)**2 for c,m in zip(cv,mu)]))
    cw=np.array(cw); f['between lines cv of width']=cw.std()/cw.mean()
    # bends
    for h in (4,8,16):   # half-window in samples (0.5px) -> 20,40,80um
        T=[];sg=[]
        for l in big:
            q=l['q']; 
            if len(q)<2*h+3: continue
            a=q[h:-h]-q[:-2*h]; b=q[2*h:]-q[h:-h]
            an=np.arctan2(a[:,1]*b[:,0]-a[:,0]*b[:,1],(a*b).sum(1)); T.append(np.abs(an)); 
        T=np.concatenate(T); f[f'turn {h*5}um mean deg']=np.degrees(T.mean()); f[f'turn {h*5}um p95/median']=np.percentile(T,95)/np.median(T); f[f'turn {h*5}um kurt']=np.mean(T**4)/np.mean(T**2)**2
        f[f'turn {h*5}um share>45deg']=(T>np.pi/4).mean()
    f['chord/arc']=np.mean([np.hypot(*(l['q'][-1]-l['q'][0]))/l['L'] for l in big])
    # orientation of the lines
    t=np.concatenate([l['t'] for l in L]); ax=np.abs(t[:,1])>0.9; ay=np.abs(t[:,0])>0.9   # along x, along y
    f['share along x']=ax.mean(); f['share along y']=ay.mean()
    f['width x-lines']=w[ax].mean(); f['width y-lines']=w[ay].mean(); f['width y/x']=w[ay].mean()/w[ax].mean(); f['peak y/x']=pk[ay].mean()/pk[ax].mean()
    return f
def table(F,names=None,thr=0.0):
    R,M=F['real'],F['made']; ks=list(R[0]); rows=[]
    for k in ks:
        r=np.array([x[k] for x in R]);m=np.array([x[k] for x in M]); a=auc(r,m); rows.append((abs(a-.5),k,r.mean(),r.std(),m.mean(),m.std(),a,auc(r,m[::2]),auc(r,m[1::2]),auc(r,m[:12]),auc(r,m[12:])))
    rows.sort(reverse=True)
    for x in rows:
        if x[0]>=thr: print(f'{x[1]:36s} real {x[2]:8.3f} +- {x[3]:6.3f}  made {x[4]:8.3f} +- {x[5]:6.3f}  AUC {x[6]:.3f}  (odd {x[7]:.2f} even {x[8]:.2f} | 1-12 {x[9]:.2f} 13-24 {x[10]:.2f})')
def allpics(fn):
    F={}
    for k,n in (('real',34),('made',24)):
        F[k]=[fn(pickle.load(open(f'{W}cache/{k}_{i:02d}.pkl','rb'))) for i in range(1,n+1)]
    return F
if __name__=='__main__':
    F=allpics(feats); pickle.dump(F,open(W+'feat1.pkl','wb')); table(F)
