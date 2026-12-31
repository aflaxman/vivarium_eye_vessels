from ridge import *
import sys,time
R=24
def cooc(p,s=1.2,frac=0.085):
    a=load(p); a=a/np.maximum(nd.gaussian_filter(a,15),5); t,d=tissue(a*20,away=5,edge=3)
    y,x,an,st,m,g,_=ridges(a,s,frac,t); k=t[np.clip(np.round(y).astype(int),0,299),np.clip(np.round(x).astype(int),0,299)]
    y,x,an=y[k],x[k],an[k]
    from scipy.spatial import cKDTree
    T=cKDTree(np.c_[y,x]); P=T.query_pairs(R*np.sqrt(2),output_type='ndarray'); P=np.r_[P,P[:,::-1]]
    i,j=P.T; dy=-(y[j]-y[i]); dx=x[j]-x[i]; c,s_=np.cos(an[i]),np.sin(an[i])
    par=np.abs(dx*c+dy*s_); per=np.abs(-dx*s_+dy*c); dt=np.abs(an[j]-an[i]); dt=np.minimum(dt,np.pi-dt)
    H=np.histogramdd(np.c_[par,per,dt],bins=[np.arange(0,R+1,2),np.arange(0,R+1,2),np.radians([0,15,30,60,75,90.001])])[0]
    # expected number with the same density: share of tissue pairs
    n=len(y); A=t.sum(); return H/(n*(n/A)*2*2*4), n/A
if __name__=='__main__':
    o={}; t0=time.time()
    for kind,ns in (('real',range(1,35)),('made',range(1,25))):
        o[kind]=np.array([cooc(path(kind,n))[0] for n in ns])
    np.savez('cooc.npz',**o); print(time.time()-t0)
    r,m=o['real'],o['made']
    names=['0-15','15-30','30-60','60-75','75-90']
    np.set_printoptions(linewidth=200,precision=2,suppress=True)
    for b in range(5):
        A=np.array([[auc(r[:,i,j,b],m[:,i,j,b]) for i in range(R//2)] for j in range(R//2)])
        print('dtheta',names[b],'rows: across 0-20,20-40.. um ; columns: along'); print(A)
        print('ratio made/real'); print((m[...,b].mean(0)/r[...,b].mean(0)).T)
