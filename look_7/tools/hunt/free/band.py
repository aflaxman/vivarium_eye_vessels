# the band 70-130 um by direction and by place
import sys; sys.path.insert(0,'/dev/shm/d/hunt/work_free')
from load import *
from scipy import ndimage as ni
from sklearn.metrics import roc_auc_score
r,m=first(); P=r+m; A=[read(p) for p in P]; y=np.r_[np.zeros(len(r)),np.ones(len(m))]
def show(name,v):
    v=np.asarray(v,float); a,b=v[y==0],v[y==1]; u=roc_auc_score(y,np.nan_to_num(v,nan=np.nanmean(v)))
    print(f'{name:40s} real {np.nanmean(a):9.4f} ({np.nanstd(a):.4f}) made {np.nanmean(b):9.4f} ({np.nanstd(b):.4f}) auc {u:.3f} {"***" if abs(u-.5)>.35 else ""}',flush=True)
FY=np.fft.fftfreq(300,.01)[:,None]; FX=np.fft.rfftfreq(300,.01)[None]; F=np.hypot(FY,FX); TH=np.degrees(np.arctan2(np.abs(FY),FX))  # 90 = varies along y = horizontal lines
yy,xx=np.mgrid[:300,:300]; ring=np.hypot(yy-150,xx-150)
def band(a,f0,f1,t0=0,t1=91): return np.fft.irfft2(np.fft.rfft2(a)*((F>=f0)&(F<f1)&(TH>=t0)&(TH<t1)),a.shape)
ed=[0,2,4,6,8,10,12,14,17,20,25,30,35,40,50,71]
E=np.array([[ (np.abs(np.fft.rfft2(a-a.mean())[(F>=f0)&(F<f1)])**2).sum() for f0,f1 in zip(ed[:-1],ed[1:])] for a in A]); E/=E.sum(1,keepdims=True)
print('share of the variance by radial frequency (cycles/mm)')
for k in range(len(ed)-1): show(f'{ed[k]}-{ed[k+1]}  wavelength {1000/max(ed[k],.33):.0f}-{1000/ed[k+1]:.0f} um',E[:,k])
B=[band(a,7,14) for a in A]; T=[a-a.mean() for a in A]
print('by place'); 
for lo,hi in ((0,40),(40,75),(75,100),(100,125),(125,150),(150,213)):
    M=(ring>=lo)&(ring<hi); show(f'band7-14 var/all var, ring {lo*10}-{hi*10} um',[b[M].var()/a[M].var() for a,b in zip(A,B)])
print('by direction (0 = varies along x = upright lines, 90 = lines along the rows), over 0.75 mm')
M=ring>75
for t0,t1 in ((0,15),(15,30),(30,45),(45,60),(60,75),(75,91)):
    show(f'band7-14 dir {t0}-{t1}',[band(a,7,14,t0,t1)[M].var()/a[M].var() for a in A])
