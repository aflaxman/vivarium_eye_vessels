import sys; sys.path.insert(0,'/dev/shm/d/hunt/work_free')
from nums import *
from sklearn.metrics import roc_auc_score
r,m=first(); P=r+m; A=[read(p) for p in P]; y=np.r_[np.zeros(len(r)),np.ones(len(m))]; D=np.load('/dev/shm/d/hunt/work_free/D.npy')
def auc(v): 
    v=np.asarray(v,float); k=np.isfinite(v); return roc_auc_score(y[k],v[k])
def show(name,v):
    v=np.asarray(v,float); a,b=v[y==0],v[y==1]; u=auc(v); print(f'{name:60s} real {np.nanmean(a):8.4f} ({np.nanstd(a):.4f}) made {np.nanmean(b):8.4f} ({np.nanstd(b):.4f}) auc {u:.3f} {"***" if abs(u-.5)>.35 else ""}',flush=True)
# contrast by distance
def lsd(a,n=7): mu=ni.uniform_filter(a.astype(np.float64),n); return mu,np.sqrt(np.maximum(ni.uniform_filter(a.astype(float)**2,n)-mu*mu,0))
S=[lsd(a) for a in A]
for x,z in ((.1,.3),(.15,.35),(.2,.5),(.2,.6),(.3,.6)):
    for w in (.6,.8,1.): show(f'local contrast {x}-{z} mm over that beyond {w} mm',[s[1][(d>x)&(d<=z)].mean()/s[1][d>w].mean() for s,d in zip(S,D)])
show('mean grey .15-.35 over beyond .6',[s[0][(d>.15)&(d<=.35)].mean()/s[0][d>.6].mean() for s,d in zip(S,D)])
# dark patches away from the middle
for n in (9,13,17):
    for q in (.6,.7):
        show(f'windows {n*10} um with mean <{q} of the median, beyond 0.6 mm',[(ni.uniform_filter(a.astype(float),n)[d>.6]<q*np.median(ni.uniform_filter(a.astype(float),n)[d>.6])).mean() for a,d in zip(A,D)])
# from a line to the next one along the normal
G=[]
for a,d in zip(A,D):
    R,th,st=ridges(a,1.3); K=R&(d>.15); K[:26]=K[-26:]=False; K[:,:26]=K[:,-26:]=False; i,j=np.nonzero(K); t=th[i,j]; nx,ny=-np.sin(t),np.cos(t); RD=ni.binary_dilation(R,np.array([[0,1,0],[1,1,1],[0,1,0]],bool)); dist1=[]
    for s in (1,-1):
        first1=np.full(len(i),np.nan)
        for q in np.arange(3,26,.5):
            hit=RD[np.round(i+s*q*ny).astype(int),np.round(j+s*q*nx).astype(int)]&np.isnan(first1); first1[hit]=q
        dist1.append(first1)
    g=np.concatenate(dist1); ok=np.isfinite(g); G.append([np.nanmean(g)*10,np.nanstd(g)/np.nanmean(g)]+[((g>=lo)&(g<hi)).sum()/len(g) for lo,hi in ((3,4.5),(4.5,6),(6,8),(8,10),(10,13),(13,17),(17,26))]+[(~ok).mean()])
G=np.array(G)
for k,n in enumerate(('next line, mean distance um','cv','30-45 um','45-60','60-80','80-100','100-130','130-170','170-260','none within 260')): show('gap: '+n,G[:,k])
# rows against upright
def ratio(a,d,lo=9,hi=17,w=20):
    K=np.clip((d-.05)/.1,0,1); b=(a-a[d>.1].mean())*K; f=np.abs(np.fft.fft2(b))**2; FY=np.fft.fftfreq(300,.01)[:,None]; FX=np.fft.fftfreq(300,.01)[None]; F=np.hypot(FY,FX); T=np.degrees(np.arctan2(np.abs(FY),np.abs(FX))); B=(F>=lo)&(F<hi); return f[B&(T>90-w)].sum()/f[B&(T<w)].sum(), f[B&(T>90-w)].sum()/f[B].sum()*90/w, f[B&(T<w)].sum()/f[B].sum()*90/w
for lo,hi,w in ((9,17,20),(9,17,30),(11,19,20),(6,20,20),(6,20,30),(11,19,30)):
    V=np.array([ratio(a,d,lo,hi,w) for a,d in zip(A,D)]); show(f'power of lines along rows / upright, {lo}-{hi}/mm, +-{w} deg',V[:,0]); show('   along rows / all directions',V[:,1]); show('   upright / all directions',V[:,2])
