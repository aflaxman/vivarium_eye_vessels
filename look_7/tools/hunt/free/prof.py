# cross and long profile of bright lines
import sys; sys.path.insert(0,'/dev/shm/d/hunt/work_free')
from load import *
from scipy import ndimage as ni
from sklearn.metrics import roc_auc_score
r,m=first(); P=r+m; A=[read(p) for p in P]; y=np.r_[np.zeros(len(r)),np.ones(len(m))]
def hess(a,s):
    xx=ni.gaussian_filter(a,s,order=(0,2)); yy=ni.gaussian_filter(a,s,order=(2,0)); xy=ni.gaussian_filter(a,s,order=(1,1))
    d=np.sqrt(((xx-yy)/2)**2+xy**2); l1=(xx+yy)/2-d; l2=(xx+yy)/2+d   # l1 most negative: across a bright line
    th=0.5*np.arctan2(2*xy,xx-yy)  # direction of eigenvector for larger eigenvalue (l2) = along the line
    return l1,l2,th
def ridges(a,s=1.5,share=0.12):
    l1,l2,th=hess(a,s); nx,ny=-np.sin(th),np.cos(th)
    g=ni.gaussian_filter(a,s); yy,xx=np.mgrid[:a.shape[0],:a.shape[1]].astype(float)
    f=lambda t: ni.map_coordinates(g,[yy+t*ny,xx+t*nx],order=1,mode='nearest')
    R=(g>=f(1))&(g>=f(-1))&(l1<0)
    st=np.where(R,-l1,0); 
    t=np.quantile(st[R],0.5) if R.any() else 0
    return R&(st>=t),th,st
if __name__=='__main__':
    # test on a drawing: horizontal lines each 8 px
    b=np.zeros((300,300),np.float32); b[::8]=200; b=ni.gaussian_filter(b,1.2)
    R,th,st=ridges(b); print('test: rows with ridges',np.unique(np.nonzero(R)[0])[:6],'theta',np.round(np.median(th[R]),3))
    T=np.arange(0,31)
    C=[];L=[]
    for a in A:
        R,th,st=ridges(a); R[:31]=R[-31:]=False; R[:,:31]=R[:,-31:]=False
        i,j=np.nonzero(R); t=th[i,j]; n=(-np.sin(t),np.cos(t)); e=(np.cos(t),np.sin(t)); mu,sd=a.mean(),a.std()
        c=[];l=[]
        for d in T:
            v=[ni.map_coordinates(a,[i+s*d*n[1],j+s*d*n[0]],order=1).mean() for s in (1,-1)]; c.append(np.mean(v))
            v=[ni.map_coordinates(a,[i+s*d*e[1],j+s*d*e[0]],order=1).mean() for s in (1,-1)]; l.append(np.mean(v))
        C.append((np.array(c))/mu); L.append(np.array(l)/mu)
    C=np.array(C);L=np.array(L)
    print('d(um)  across real made auc | along real made auc')
    for k,d in enumerate(T):
        print(f'{d*10:4d}  {C[y==0,k].mean():.3f} {C[y==1,k].mean():.3f} {roc_auc_score(y,C[:,k]):.2f} | {L[y==0,k].mean():.3f} {L[y==1,k].mean():.3f} {roc_auc_score(y,L[:,k]):.2f}')
