import sys; sys.path.insert(0,'/dev/shm/d/hunt/work_free')
from load import *
from prof import ridges
from scipy import ndimage as ni
from sklearn.metrics import roc_auc_score
r,m=first(); P=r+m; A=[read(p) for p in P]; y=np.r_[np.zeros(len(r)),np.ones(len(m))]; D=np.load('/dev/shm/d/hunt/work_free/D.npy')
def auc(v): return roc_auc_score(y,v)
# test: drawing with lines along rows -> orientation 0
b=np.zeros((300,300),np.float32); b[::9]=200; b=ni.gaussian_filter(b,1.2); R,th,st=ridges(b); print('test rows: angle deg',np.degrees(np.median(np.abs(th[R]))))
nb=6; ed=np.linspace(0,90,nb+1); T=np.arange(-7,8)
cnt=np.zeros((len(A),nb)); stv=cnt.copy(); pk=cnt.copy(); wid=cnt.copy(); tro=cnt.copy(); nxt=cnt.copy()
for i,a in enumerate(A):
    R,th,st=ridges(a); R&=D[i]>.1; R[:12]=R[-12:]=False; R[:,:12]=R[:,-12:]=False
    ii,jj=np.nonzero(R); t=th[ii,jj]; ang=np.degrees(np.arccos(np.clip(np.abs(np.cos(t)),0,1))); n=(-np.sin(t),np.cos(t))
    prof=np.array([ni.map_coordinates(a,[ii+d*n[1],jj+d*n[0]],order=1) for d in np.arange(-10,10.1,.5)])
    b=np.minimum((ang/15).astype(int),nb-1); mu=a.mean()
    for k in range(nb):
        q=prof[:,b==k].mean(1); cnt[i,k]=(b==k).mean(); stv[i,k]=st[ii,jj][b==k].mean()/a.std(); pk[i,k]=q[20]/mu; q=(q+q[::-1])/2; half=q[20:]; lo=half[:12].min(); tro[i,k]=lo/mu
        h=(half[0]+lo)/2; w=np.argmax(half<h); wid[i,k]=2*5*(w-1+(half[w-1]-h)/(half[w-1]-half[w])); nxt[i,k]=half[14:20].max()/mu
for nm,V in (('share of line px',cnt),('ridge strength/sd',stv),('peak/mean',pk),('trough/mean',tro),('width um (half depth)',wid),('next line 70-100um /mean',nxt)):
    print(nm,'| angle to the rows:',' '.join(f'{int(ed[k])}-{int(ed[k+1])}' for k in range(nb)))
    print('  real',np.round(V[y==0].mean(0),3),'sd',np.round(V[y==0].std(0),3)); print('  made',np.round(V[y==1].mean(0),3),'sd',np.round(V[y==1].std(0),3)); print('  auc ',np.round([auc(V[:,k]) for k in range(nb)],2), 'ratio flat/upright: real %.3f made %.3f auc %.3f'%((V[y==0,0]/V[y==0,-1]).mean(),(V[y==1,0]/V[y==1,-1]).mean(),auc(V[:,0]/V[:,-1])))
