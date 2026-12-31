import sys; sys.path.insert(0,'/dev/shm/d/hunt/work_free')
from load import *
from sklearn.metrics import roc_auc_score
r,m=first(); A=[read(p) for p in r+m]; y=np.r_[np.zeros(len(r)),np.ones(len(m))]
w=np.hanning(300)[:,None]*np.hanning(300)[None]
P=[]
for a in A:
    b=(a-a.mean())/a.std(); f=np.abs(np.fft.fft2(b*w))**2; P.append(f)
P=np.array(P)
fy=np.abs(np.fft.fftfreq(300,0.01)); fx=np.abs(np.fft.fftfreq(300,0.01))  # cycles/mm
eb=np.array([0,1,3,6,10,14,18,22,26,30,35,40,45,50.01])
n=len(eb)-1
L=np.zeros((len(A),n,n))
for i in range(n):
    for j in range(n):
        M=((fy>=eb[i])&(fy<eb[i+1]))[:,None]&((fx>=eb[j])&(fx<eb[j+1]))[None]
        L[:,i,j]=np.log10(P[:,M].mean(1)+1e-9)
D=(L[y==1].mean(0)-L[y==0].mean(0)); S=np.sqrt((L[y==1].var(0)+L[y==0].var(0))/2)
AU=np.array([[roc_auc_score(y,L[:,i,j]) for j in range(n)] for i in range(n)])
print('cols fx (along rows), rows fy; edges',eb)
print('log10 ratio made/real'); print(np.array2string(D,precision=2,suppress_small=True,floatmode='fixed'))
print('AUC'); print(np.array2string(AU,precision=2,floatmode='fixed'))
print('real log10 power'); print(np.array2string(L[y==0].mean(0),precision=1,floatmode='fixed'))
