import numpy as np
import n5_uneven as n5
from common import auc
from scipy import ndimage as ndi
n=300; q=np.fft.fftfreq(n); r=np.hypot(q[:,None],q[None,:]); E=[5,6.5,8,10,13,17,22,30,45,75]
S={}
for k,N in (('real',34),('made',24)):
    for i in range(1,N+1):
        a=n5.load('/dev/shm/d/hunt/%s/%02d_deep.png'%(k,i)); reg=n5.frame(a,4)&(n5.distance(a)>12); t=ndi.gaussian_filter(reg.astype(float),4)*reg; a=a/a[reg].mean()
        for thr in (1.2,2.0,2.8):
            b=n5.crest(a,thr).astype(float); P=np.abs(np.fft.fft2((b-(b*t).sum()/t.sum())*t))**2/(t**2).sum()/b[reg].mean()
            S.setdefault((thr,k),[]).append([P[(r>1/E[j+1])&(r<=1/E[j])].mean() for j in range(9)]+[b[reg].mean()*1e4])
print('waves px       ',['%g-%g'%(E[j],E[j+1]) for j in range(9)],'crest px per mm2')
for thr in (1.2,2.0,2.8):
    R,M=np.array(S[thr,'real']),np.array(S[thr,'made']); print('lines above %.1f means: made/real'%thr,(M.mean(0)/R.mean(0)).round(2),' AUC',[round(float(auc(R[:,j],M[:,j])),2) for j in range(10)]); print('    real',R.mean(0).round(2))
