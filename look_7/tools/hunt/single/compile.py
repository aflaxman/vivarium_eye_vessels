import sys; sys.path.insert(0,'/dev/shm/d/hunt/work_single')
import os,numpy as np
from scipy.stats import rankdata
W='/dev/shm/d/hunt/work_single/'; N=['under_upper','bead_skew','glints','y_over_x','faint_width','dip','long_share','hooks']
def rd(f):
    D={}
    if os.path.exists(W+f):
        for l in open(W+f):
            p=l.split(); 
            if len(p)==9 and p[0]!='picture': D[p[0]]=[float(v) for v in p[1:]]
    return D
def auc(r,m): k=rankdata(np.r_[r,m]); return (k[len(r):].sum()-len(m)*(len(m)+1)/2)/(len(r)*len(m))
A=rd('first_half.txt');B=rd('second_half.txt');M=rd('mended.txt')
g=lambda D,s: np.array([v for k,v in sorted(D.items()) if k.startswith(s)])
for nm,D in (('first half',A),('second half',B)):
    r,m=g(D,'real'),g(D,'made'); print(nm,'real',len(r),'made',len(m))
    if len(r) and len(m):
        for j,n in enumerate(N): h=len(m)//2; print(f'  {n:12s} real {r[:,j].mean():.4f} +- {r[:,j].std():.4f}  made {m[:,j].mean():.4f} +- {m[:,j].std():.4f}  AUC {auc(r[:,j],m[:,j]):.3f}  (made first 12 {auc(r[:,j],m[:h,j]):.2f}, last 12 {auc(r[:,j],m[h:,j]):.2f})')
if M and A:
    r=g(A,'real'); m=g(M,'mended'); q=np.array([A[k] for k in sorted(A) if k.startswith('made') and int(k[5:7])%2==1]); print('mended made pictures',len(m),'(first half, odd numbers) against real 1-34')
    if len(r) and len(q):
        for j,n in enumerate(N): print(f'  {n:12s} real {r[:,j].mean():.4f}  made as it is {q[:,j].mean():.4f} AUC {auc(r[:,j],q[:,j]):.2f}  mended {m[:,j].mean():.4f} AUC {auc(r[:,j],m[:,j]):.2f}')
