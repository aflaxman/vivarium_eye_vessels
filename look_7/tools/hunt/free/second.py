# how far neighbours run parallel; second order energies of the strength of lines of one direction
import sys; sys.path.insert(0,'/dev/shm/d/hunt/work_free')
from nums import *
from sklearn.metrics import roc_auc_score
r,m=first(); P=r+m; A=[read(p) for p in P]; y=np.r_[np.zeros(len(r)),np.ones(len(m))]; D=np.load('/dev/shm/d/hunt/work_free/D.npy')
def auc(v): 
    v=np.asarray(v,float); k=np.isfinite(v); return roc_auc_score(y[k],v[k])
def show(name,v):
    v=np.asarray(v,float); a,b=v[y==0],v[y==1]; u=auc(v); print(f'{name:56s} real {np.nanmean(a):8.4f} ({np.nanstd(a):.4f}) made {np.nanmean(b):8.4f} ({np.nanstd(b):.4f}) auc {u:.3f} {"***" if abs(u-.5)>.35 else ""}',flush=True)
V=[]
for a,d in zip(A,D):
    l1,l2,t=hess(a,1.5); w=np.maximum(-l1-np.maximum(l2,0),0); K=d>.1; w=w*K; c,s=w*np.cos(2*t),w*np.sin(2*t); row=[]
    for q in (3,6,10,16,25,40):
        W=ni.gaussian_filter(w,q)+1e-9; R=np.hypot(ni.gaussian_filter(c,q),ni.gaussian_filter(s,q))/W; row.append((R*w).sum()/w.sum())
    V.append(row)
V=np.array(V)
for k,q in enumerate((3,6,10,16,25,40)): show(f'agreement of directions within about {q*10} um',V[:,k])
# oriented band energies
FY=np.fft.fftfreq(360,.01)[:,None]; FX=np.fft.fftfreq(360,.01)[None]; F=np.hypot(FY,FX)+1e-9; T=np.arctan2(FY,FX)
def G(f0,bw,t0,tw):
    dt=(T-t0+np.pi)%(2*np.pi)-np.pi; return np.exp(-(np.log(F/f0))**2/(2*bw**2))*np.exp(-dt**2/(2*tw**2))
nT=8; first1=[G(12,.25,np.pi*k/nT,.3) for k in range(nT)]
f2=[2.,4.]; second2=[[G(f,.35,np.pi*k/4,.5) for k in range(4)] for f in f2]
out=np.zeros((len(A),nT)); o2=np.zeros((len(A),len(f2),2,nT))   # second: along or across the line direction
for i,(a,d) in enumerate(zip(A,D)):
    K=np.clip((d-.05)/.1,0,1); b=np.pad((a-a[d>.1].mean())*K,30); fa=np.fft.fft2(b); 
    for k in range(nT):
        e=np.abs(np.fft.ifft2(fa*first1[k])); inn=e[30:330,30:330]; mn=(inn*K).sum()/K.sum(); out[i,k]=mn
        ee=np.pad((inn-mn)*K,30); fe=np.fft.fft2(ee)
        for j in range(len(f2)):
            en=[np.abs(np.fft.ifft2(fe*second2[j][q])).mean()/mn for q in range(4)]
            across=int(round(k/2))%4; o2[i,j,0,k]=en[(across+2)%4]; o2[i,j,1,k]=en[across]
for k in range(nT): show(f'line energy at 83 um, wave direction {180*k//nT} deg (90 = lines along rows)',out[:,k]/out.mean(1))
for j,f in enumerate(f2):
    show(f'uneven strength at {1000/f:.0f} um ALONG the lines',o2[:,j,0].mean(1)); show(f'uneven strength at {1000/f:.0f} um ACROSS the lines',o2[:,j,1].mean(1)); show(f'  along/across',(o2[:,j,0]/o2[:,j,1]).mean(1))
