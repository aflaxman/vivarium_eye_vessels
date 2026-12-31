import sys; sys.path.insert(0,'/dev/shm/d/hunt/work_free')
from head_part import *
from load import first
from sklearn.metrics import roc_auc_score
r,m=first(); P=r+m; A=[read(p) for p in P]; y=np.r_[np.zeros(len(r)),np.ones(len(m))]; D=[outline(a) for a in A]
def show(name,v):
    v=np.asarray(v,float); a,b=v[y==0],v[y==1]; print(f'{name:66s} real {np.nanmean(a):7.4f} ({np.nanstd(a):.4f}) made {np.nanmean(b):7.4f} ({np.nanstd(b):.4f}) auc {roc_auc_score(y,np.nan_to_num(v)):.3f}',flush=True)
out=[]; edges=(4,5.5,7,11,15)
for a,d in zip(A,D):
    R,th,st=ridges(a,1.6); K=R&(d>.15); K[:26]=K[-26:]=False; K[:,:26]=K[:,-26:]=False; i,j=np.nonzero(K); t0=th[i,j]; nx,ny=-np.sin(t0),np.cos(t0); W=ni.binary_dilation(R,np.array([[0,1,0],[1,1,1],[0,1,0]],bool)); near=ni.distance_transform_edt(~R,return_indices=True)[1]
    g=[];ang=[];s2=[]
    for t in (1,-1):
        f=np.full(len(i),np.nan); an=f.copy(); s_=f.copy()
        for q in np.arange(3,26,.5):
            yy=np.round(i+t*q*ny).astype(int); xx=np.round(j+t*q*nx).astype(int); h=W[yy,xx]&np.isnan(f); f[h]=q+1; ni_,nj_=near[0][yy,xx],near[1][yy,xx]; df=np.degrees(np.abs((th[ni_,nj_]-t0+np.pi/2)%np.pi-np.pi/2)); an[h]=df[h]; s_[h]=st[ni_,nj_][h]
        g.append(f); ang.append(an); s2.append(s_)
    g=np.concatenate(g); ang=np.concatenate(ang); s2=np.concatenate(s2); s1=np.r_[st[i,j],st[i,j]]; dd=np.r_[d[i,j],d[i,j]]; w=np.minimum(s1,s2); q1,q2=np.nanquantile(w,[1/3,2/3]); n=(g>=4)&(g<5.5); far=(g>=7)&(g<11); N=len(g); ratio=lambda M: (n&M).sum()/max((far&M).sum(),1)
    # local agreement of directions (how fan- or bundle-like): structure tensor at 60 um
    c,s=np.cos(2*th)*st*R,np.sin(2*th)*st*R; ww=ni.gaussian_filter(st*R,6)+1e-9; co=np.hypot(ni.gaussian_filter(c,6),ni.gaussian_filter(s,6))/ww; cc=np.r_[co[i,j],co[i,j]]; c1,c2=np.quantile(cc,[1/3,2/3])
    L=ni.gaussian_filter(a,10); L=np.r_[L[i,j],L[i,j]]; b1,b2=np.quantile(L,[1/3,2/3])
    out.append([ratio(g>0),ratio(ang<20),ratio((ang>=20)&(ang<50)),ratio(ang>=50),(n&(ang<20)).sum()/N,(n&(ang>=20)).sum()/N,(far&(ang<20)).sum()/N,(far&(ang>=20)).sum()/N,ratio(w<q1),ratio((w>=q1)&(w<q2)),ratio(w>=q2),ratio(cc<c1),ratio((cc>=c1)&(cc<c2)),ratio(cc>=c2),ratio(L<b1),ratio((L>=b1)&(L<b2)),ratio(L>=b2),ratio(dd<.4),ratio((dd>=.4)&(dd<.8)),ratio(dd>=.8)])
O=np.array(out)
for k,n in enumerate(('ratio 40-55 / 70-110 um, all','  the two lines parallel within 20 deg','  20-50 deg','  over 50 deg','share: next line at 40-55 um and parallel','share: next line at 40-55 um, not parallel','share: 70-110 um and parallel','share: 70-110 um, not parallel','ratio, weaker of the two lines in the weakest third','  middle third','  strongest third','ratio, directions around disagree (lowest third)','  middle','  agree (highest third)','ratio, dark surroundings (0.1 mm Gauss)','  middle','  bright surroundings','ratio, 0.15-0.4 mm from the outline','  0.4-0.8','  beyond 0.8')): show(n,O[:,k])
