from base import *
def prune(sk,L):
    """cut free twigs shorter than L pixels, once"""
    sk=sk.copy(); c=crossing(sk); j=c>=3
    jd=nd.binary_dilation(j,S8)&sk
    seg=sk&~jd; lab,n=nd.label(seg,S8)
    if n==0: return sk
    ends=(c==1)
    size=np.bincount(lab.ravel(),minlength=n+1)
    has_end=np.bincount(lab[ends&seg].ravel(),minlength=n+1)>0
    touch=np.zeros(n+1,bool); nb=nd.grey_dilation(np.where(jd,1,0),footprint=S8)>0
    touch[np.unique(lab[nb&seg])]=True
    kill=has_end&touch&(size<L); kill[0]=False
    sk[kill[lab]]=False
    return skeletonize(sk)
def graph_numbers(b,t,L=4):
    A=t.sum()*PX*PX
    sk=skeletonize(b); sk=prune(sk,L)
    lab,n=nd.label(sk,S8); sz=np.bincount(lab.ravel(),minlength=n+1); keep=sz>=6; keep[0]=False; sk=keep[lab]
    c=crossing(sk); s=sk&t
    j=(c>=3); jl,nj=nd.label(nd.binary_dilation(j,S8)&sk,S8)
    cen=np.array(nd.center_of_mass(j,jl,range(1,nj+1))) if nj else np.zeros((0,2))
    inj=sum(t[int(round(y)),int(round(x))] for y,x in cen if np.isfinite(y))
    e=((c==1)&t).sum()
    # length: 4-neighbour steps 1, diagonal sqrt2
    q=sk; len_=((q[:,1:]&q[:,:-1]&t[:,1:]).sum()+(q[1:]&q[:-1]&t[1:]).sum()+1.41421*((q[1:,1:]&q[:-1,:-1]&~q[1:,:-1]&~q[:-1,1:]&t[1:,1:]).sum()+(q[1:,:-1]&q[:-1,1:]&~q[1:,1:]&~q[:-1,:-1]&t[1:,1:]).sum()))*PX
    # closed cells of the skeleton
    hl,nh=nd.label(~sk); hs=np.bincount(hl.ravel(),minlength=nh+1); 
    edge=np.unique(np.r_[hl[0],hl[-1],hl[:,0],hl[:,-1]]); ok=np.ones(nh+1,bool); ok[0]=False; ok[edge]=False
    cm=np.array(nd.center_of_mass(~sk,hl,range(1,nh+1))) if nh else np.zeros((0,2))
    inside=np.r_[False,[t[int(y),int(x)] for y,x in cm]]
    area=hs[ok&inside]*PX*PX*1e6  # um2
    return dict(len_mm=len_/A,joint_mm=inj/len_,end_mm=e/len_,je=inj/(inj+e),
      cells=len(area)/A, cells_small=((area<2500).sum())/A, cells_mid=(((area>=2500)&(area<10000)).sum())/A, cells_big=((area>=10000).sum())/A,
      cell_med=np.median(area) if len(area) else np.nan)
def mask_numbers(b,t):
    A=t.sum()*PX*PX; b=b&t
    l,n=nd.label(b,S8); sz=np.bincount(l.ravel())[1:]; sz=sz[sz>=8]
    bg,m=nd.label(~b); hs=np.bincount(bg.ravel())[1:]
    return dict(pieces=len(sz)/A, holes=(m-1)/A, big_piece=np.sort(sz)[::-1][:1].sum()/b.sum(), big5=np.sort(sz)[::-1][:5].sum()/b.sum(), wmean=(sz.astype(float)**2).sum()/sz.sum())
def numbers(p):
    a=load(p); t,d=tissue(a); out={}
    for sg in (0.7,1.2):
        g=nd.gaussian_filter(a,sg); g=g/np.maximum(nd.gaussian_filter(a,12),4)  # brightness against the 0.12 mm around
        for q in (12,20,28):
            th=np.percentile(g[t],100-q); b=g>th
            for k,v in {**mask_numbers(b,t),**graph_numbers(b,t)}.items(): out[f's{sg}q{q}_{k}']=v
    out['tissue']=t.mean()
    return out
if __name__=='__main__':
    # test on a drawing: a square net of 0.1 mm meshes has joints every 0.1 mm and cells of 0.09x0.09; parallel lines have none
    net=np.zeros((300,300),bool); net[::10]=True; net[:,::10]=True; t=np.zeros_like(net); t[20:280,20:280]=True
    print('net',graph_numbers(net,t))
    par=np.zeros((300,300),bool); par[::10,30:200]=True; print('par',graph_numbers(par,t))
