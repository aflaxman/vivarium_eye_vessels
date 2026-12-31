import sys; sys.path.insert(0,'/dev/shm/d/hunt/work_free')
from nums import *
from sklearn.metrics import roc_auc_score
r,m=first(); P=r+m; A=[read(p) for p in P]; y=np.r_[np.zeros(len(r)),np.ones(len(m))]; D=np.load('/dev/shm/d/hunt/work_free/D.npy')
def auc(v): 
    v=np.asarray(v,float); k=np.isfinite(v); return roc_auc_score(y[k],v[k])
def show(name,v):
    v=np.asarray(v,float); a,b=v[y==0],v[y==1]; u=auc(v); print(f'{name:56s} real {np.nanmean(a):8.3f} ({np.nanstd(a):.3f}) made {np.nanmean(b):8.3f} ({np.nanstd(b):.3f}) auc {u:.3f} {"***" if abs(u-.5)>.35 else ""}',flush=True)
# (6) direction by the strength of the line
Q=[]
for a,d in zip(A,D):
    R,th,st=ridges(a); R&=d>.1; s=st[R]; c=np.cos(2*th[R]); q=np.argsort(np.argsort(s))/len(s); Q.append([c[(q>=lo)&(q<lo+.2)].mean() for lo in (0,.2,.4,.6,.8)]+[c[q>.95].mean()])
Q=np.array(Q)
for k,n in enumerate(('weakest fifth of the lines','2nd','3rd','4th','strongest fifth','strongest 5%')): show('cos(2 angle to rows), '+n,Q[:,k])
# joints by angle, pieces
def nbrs(S):
    return ni.convolve(S.astype(np.int16),np.ones((3,3),np.int16),mode='constant')*S-S
def trace(S,p,start,n):
    path=[p,start]; 
    while len(path)<=n:
        i,j=path[-1]; c=[(i+u,j+v) for u in (-1,0,1) for v in (-1,0,1) if (u or v) and 0<=i+u<S.shape[0] and 0<=j+v<S.shape[1] and S[i+u,j+v] and (i+u,j+v) not in path and max(abs(i+u-path[-2][0]),abs(j+v-path[-2][1]))>1]
        if not c: break
        path.append(c[0])
    return path
def joint_angles(S,o,n=5):
    nb=nbrs(S); J,k=ni.label((nb>=3)&S,s8); out=[]
    for q,sl in enumerate(ni.find_objects(J),1):
        ii,jj=np.nonzero(J[sl]==q); ii+=sl[0].start; jj+=sl[1].start; ci,cj=ii.mean(),jj.mean()
        if not o[int(ci),int(cj)]: continue
        T=S.copy(); T[ii,jj]=False; br=[]
        i0,i1,j0,j1=max(ii.min()-1,0),ii.max()+2,max(jj.min()-1,0),jj.max()+2
        cand=[(i,j) for i in range(i0,min(i1,300)) for j in range(j0,min(j1,300)) if T[i,j]]
        seen=set()
        for c in cand:
            if c in seen: continue
            g=[x for x in cand if max(abs(x[0]-c[0]),abs(x[1]-c[1]))<=1]; seen.update(g)
            pa=trace(T,(int(round(ci)),int(round(cj))),c,n)
            if len(pa)>=n: br.append(np.arctan2(pa[-1][0]-ci,pa[-1][1]-cj))
        if len(br)==3:
            dd=[(abs((br[x]-br[z]+np.pi)%(2*np.pi)-np.pi),x,z) for x,z in ((0,1),(0,2),(1,2))]; w=max(dd); t=({0,1,2}-{w[1],w[2]}).pop(); side=min(abs((br[t]-br[w[1]]+np.pi)%(2*np.pi)-np.pi),abs((br[t]-br[w[2]]+np.pi)%(2*np.pi)-np.pi)); out.append((np.degrees(w[0]),np.degrees(side)))
    return np.array(out).reshape(-1,2)
t=np.zeros((300,300),bool); t[100,20:280]=True; t[60:100,100]=True; 
for k in range(1,40): t[100-k,200+k]=True
print('test joints: expect (180,90) and (180,45):',np.round(joint_angles(t,np.ones_like(t)),0).tolist())
V=[]
for a,d in zip(A,D):
    o=d>.1; B=a>np.percentile(a[o],75); S=skeletonize(B); L=(S&o).sum()*.0115; an=joint_angles(S,o); nb=nbrs(S)
    row=[len(an)/L]+[((an[:,1]>=lo)&(an[:,1]<hi)).sum()/L for lo,hi in ((0,45),(45,65),(65,80),(80,121))]+[an[:,0].mean()]
    T=S&~ni.binary_dilation((nb>=3)&S,s8); lab,n=ni.label(T,s8); sz=np.bincount(lab.ravel())[1:]; keep=np.nonzero(sz>=8)[0]+1; g=ni.gaussian_filter(a,.7); mu=a[o].mean()
    dt=ni.distance_transform_edt(B); mb=ni.mean(g,lab,keep)/mu; sb=ni.standard_deviation(g,lab,keep)/mu; wd=2*ni.mean(dt,lab,keep); ob=ni.find_objects(lab); ch=[]
    for q in keep:
        s=ob[q-1]; h=np.hypot(s[0].stop-s[0].start,s[1].stop-s[1].start); ch.append(h/sz[q-1])
    row+=[sz[keep-1].mean()*10,sz[keep-1].std()/sz[keep-1].mean(),np.percentile(sz[keep-1],95)*10,mb.std()/mb.mean(),np.mean(sb/mb),wd.mean()*10,wd.std()/wd.mean(),np.mean(ch)]
    V.append(row)
V=np.array(V)
for k,n in enumerate(('3-way joints /mm of line','  side branch leaves at <45 deg','  45-65','  65-80','  >80','straightest pair, mean angle','piece length um (>=80)','spread of length (cv)','95th pct length um','spread of brightness between pieces (cv)','unevenness along a piece (cv)','width um','spread of width between pieces (cv)','straightness (box diagonal/length)')): show(n,V[:,k])
