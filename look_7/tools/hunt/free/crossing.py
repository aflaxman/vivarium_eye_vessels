# do two lines cross (four arms) or join (three arms)? and the links: short pieces with a joint at both ends
import sys; sys.path.insert(0,'/dev/shm/d/hunt/work_free')
from head_part import *
from load import first
from skimage.morphology import skeletonize
from sklearn.metrics import roc_auc_score
r,m=first(); P=r+m; A=[read(p) for p in P]; y=np.r_[np.zeros(len(r)),np.ones(len(m))]; D=[outline(a) for a in A]; s8=np.ones((3,3),int)
def show(name,v):
    v=np.asarray(v,float); a,b=v[y==0],v[y==1]; print(f'{name:62s} real {np.nanmean(a):7.3f} ({np.nanstd(a):.3f}) made {np.nanmean(b):7.3f} ({np.nanstd(b):.3f}) made/real {np.nanmean(b)/np.nanmean(a):.2f} auc {roc_auc_score(y,np.nan_to_num(v)):.3f}',flush=True)
def arms(S,o,g,mu,near=3,ln=5):
    nb=ni.convolve(S.astype(np.int16),np.ones((3,3),np.int16),mode='constant')*S-S; J=(nb>=3)&S
    C,n=ni.label(ni.binary_dilation(J,s8,iterations=1),s8)           # joints closer than about 30 um count as one place
    T=S&~(C>0); L,k=ni.label(T,s8); sz=np.bincount(L.ravel(),minlength=k+1); touch=ni.grey_dilation(C,footprint=s8)*T   # which place a piece touches
    pairs={}
    for q,c in zip(L[touch>0],touch[touch>0]): pairs.setdefault(q,set()).add(c)
    cnt=np.zeros(n+1,int); 
    for q,cs in pairs.items():
        if sz[q]>=ln or len(cs)>1:
            for c in cs: cnt[c]+=1
    pos=np.array(ni.center_of_mass(C>0,C,range(1,n+1))).round().astype(int).reshape(-1,2); ok=o[pos[:,0],pos[:,1]]; cnt=cnt[1:][ok]
    link=np.array([q for q,cs in pairs.items() if len(cs)==2]); ll=sz[link]; pk=ni.mean(g,L,link)/mu if len(link) else np.array([]); lp=np.array(ni.center_of_mass(T,L,link)).round().astype(int).reshape(-1,2); w=o[lp[:,0],lp[:,1]]
    rest=np.array([q for q,cs in pairs.items() if len(cs)<2 and sz[q]>=8]); 
    return cnt,ll[w],pk[w],ni.mean(g,L,rest).mean()/mu
for q in (70,75,80):
    V=[]
    for a,d in zip(A,D):
        o=d>.1; B=a>np.percentile(a[o],q); S=skeletonize(B); mm=o.sum()*1e-4; g=ni.gaussian_filter(a,.7); mu=a[o].mean(); cnt,ll,pk,rs=arms(S,o,g,mu)
        V.append([(cnt==3).sum()/mm,(cnt>=4).sum()/mm,(cnt>=4).sum()/max((cnt>=3).sum(),1),(ll<=4).sum()/mm,((ll>4)&(ll<=8)).sum()/mm,((ll>8)&(ll<=15)).sum()/mm,(ll>15).sum()/mm,pk.mean(),rs])
    V=np.array(V); print('level p',q)
    for k,n in enumerate(('places with three arms /mm2','places with four or more arms /mm2','  their share','links (joint at both ends) up to 40 um beyond the joints /mm2','links 50-80 um /mm2','links 90-150 um /mm2','links longer /mm2','brightness of the links / mean grey','brightness of the pieces with a free end / mean grey')): show(n,V[:,k])
