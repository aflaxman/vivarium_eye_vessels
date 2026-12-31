from ridge import *
from scipy.spatial import cKDTree
def numbers(p):
    """how parallel the line pieces within a disc are: length of the mean of exp(2i*direction) over the pieces within R of a piece, corrected for the number"""
    a0=load(p); a=a0/np.maximum(nd.gaussian_filter(a0,15),5); t,d=tissue(a0,away=5,edge=3); o={}
    for s,fr in ((1.2,.085),):
        y,x,an,st,m,g,_=ridges(a,s,fr,t); iy=np.clip(np.round(y).astype(int),0,299); ix=np.clip(np.round(x).astype(int),0,299)
        k=t[iy,ix]; y,x,an,iy,ix=[v[k] for v in (y,x,an,iy,ix)]; n=len(y); z=np.exp(2j*an); z0=z.mean()
        T=cKDTree(np.c_[y,x]); prev=None
        M=T.sparse_distance_matrix(T,24,output_type='coo_matrix'); i,j,r=M.row,M.col,M.data
        c=np.real(z[i]*np.conj(z[j]))
        edges=[0.1,2,3,4,5,6,7,8,10,12,15,18,21,24]
        ref=abs(z0)**2
        for lo,hi in zip(edges[:-1],edges[1:]):
            q=(r>=lo)&(r<hi); o[f's{s}_order_{int(lo*10)}-{int(hi*10)}um']=c[q].mean()-ref
        # only beside (across), pieces not along the own line
        dy=-(y[j]-y[i]); dx=x[j]-x[i]; al=np.abs(dx*np.cos(an[i])+dy*np.sin(an[i])); ac=np.abs(-dx*np.sin(an[i])+dy*np.cos(an[i]))
        for lo,hi in ((2,3),(3,4),(4,5),(5,6),(6,7),(7,8),(8,10),(10,13),(13,17)):
            q=(ac>=lo)&(ac<hi)&(al<=2); o[f's{s}_beside_{lo}0-{hi}0um']=c[q].mean()-ref; o[f's{s}_nbeside_{lo}0-{hi}0um']=q.sum()/n/(n/t.sum())/(8*(hi-lo))
        for lo,hi in ((2,4),(4,6),(6,8),(8,10),(10,13),(13,17)):
            q=(al>=lo)&(al<hi)&(ac<=2); o[f's{s}_ahead_{lo}0-{hi}0um']=c[q].mean()-ref
    return o
