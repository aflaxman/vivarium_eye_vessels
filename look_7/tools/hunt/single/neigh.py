import sys; sys.path.insert(0,'/dev/shm/d/hunt/work_single')
from feat1 import *
from run_eq import allp
from prof import faz
from scipy import ndimage as nd
def fn(D):
    f={}; I=D['I']; L=D['lines']; M=faz(I); d=nd.distance_transform_edt(~M)
    N=900; ID=np.zeros((N,N),np.int32); TY=np.zeros((N,N)); TX=np.zeros((N,N))
    for i,l in enumerate(L):
        q=l['q']; s=np.linspace(0,len(q)-1,len(q)*3); y=np.interp(s,np.arange(len(q)),q[:,0]);x=np.interp(s,np.arange(len(q)),q[:,1]); yi=np.clip(np.round(y*3).astype(int),0,N-1); xi=np.clip(np.round(x*3).astype(int),0,N-1); ID[yi,xi]=i+1
        k=np.round(s).astype(int); TY[yi,xi]=l['t'][k,0]; TX[yi,xi]=l['t'][k,1]
    g=nd.grey_dilation(ID,size=(3,3)); mx=ID>0; ii=nd.distance_transform_edt(~mx,return_distances=False,return_indices=True)
    q=np.concatenate([l['q'][::2] for l in L]); t=np.concatenate([l['t'][::2] for l in L]); own=np.concatenate([[i+1]*len(l['q'][::2]) for i,l in enumerate(L)]); pk=np.concatenate([l['prof'][::2,C0-1:C0+2].max(1) for l in L])
    keep=(nd.map_coordinates(d,q.T,order=1,mode='nearest')>8)&(q.min(1)>16)&(q.max(1)<283); q=q[keep];t=t[keep];own=own[keep];pk=pk[keep]
    R=np.arange(1.0,15.01,1/3.); D1=[];A1=[]
    for sg in (1,-1):
        yy=q[:,0][:,None]+sg*t[:,1][:,None]*R; xx=q[:,1][:,None]-sg*t[:,0][:,None]*R; yi=np.clip(np.round(yy*3).astype(int),0,N-1); xi=np.clip(np.round(xx*3).astype(int),0,N-1)
        h=g[yi,xi]; ok=(h>0)&(h!=own[:,None]); j=ok.argmax(1); has=ok.any(1); dist=np.where(has,R[j],np.nan)
        y0=yi[np.arange(len(q)),j]; x0=xi[np.arange(len(q)),j]; yy0=ii[0][y0,x0]; xx0=ii[1][y0,x0]; c=np.abs(TY[yy0,xx0]*t[:,0]+TX[yy0,xx0]*t[:,1]); A1.append(np.where(has,np.degrees(np.arccos(np.clip(c,0,1))),np.nan)); D1.append(dist)
    dd=np.array(D1); a=np.array(A1); v=dd[np.isfinite(dd)]; 
    f['neighbour distance median px']=np.median(v); f['neighbour distance mean']=v.mean(); f['neighbour distance cv']=v.std()/v.mean()
    for u in (2.5,3.5,4.5): f[f'share of neighbours nearer {u}px']=(v<u).mean()
    f['share of neighbours beyond 8px']=(v>8).mean(); m=np.isfinite(dd)&(dd>=2.5)&(dd<=8); f['neighbour angle mean deg']=a[m].mean(); f['share parallel <15deg']=(a[m]<15).mean(); f['share crossing >60deg']=(a[m]>60).mean()
    both=np.isfinite(dd).all(0)&(dd.min(0)>=2.5)&(dd.max(0)<=9); f['two sides uneven |a-b|/(a+b)']=(np.abs(dd[0]-dd[1])/dd.sum(0))[both].mean(); f['parallel on both sides <20']=((a[0]<20)&(a[1]<20))[both].mean()
    # shape of maxima along the line
    H=[];W=[]
    C=nd.spline_filter(I,3,mode='nearest')
    for l in L:
        p=l['prof'][:,C0-1:C0+2].max(1); n=len(p)
        if n<16: continue
        i=np.flatnonzero((p[1:-1]>p[:-2])&(p[1:-1]>=p[2:]))+1; med=np.median(p)
        for z in i:
            if z<5 or z>n-6 : continue
            H.append(p[z]/med); W.append([p[z-k]/p[z]/2+p[z+k]/p[z]/2 for k in (1,2,3,4,5)])
    H=np.array(H);W=np.array(W); hi=H>np.quantile(H,.8)
    for j,k in enumerate((1,2,3,4,5)): f[f'along max: level {k*5}um off, all']=W[:,j].mean(); f[f'along max: level {k*5}um off, highest 20%']=W[hi,j].mean()
    f['height of highest 20%']=H[hi].mean()
    return f
if __name__=='__main__':
    for c in ('cache_eq','cache'):
        print(c); table(allp(fn,c),thr=0.0 if c=='cache_eq' else 0.2)
